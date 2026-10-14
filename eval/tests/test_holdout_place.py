"""eval/holdout_place.py: the filters, the fixed order, the commands, and the verdict line through main() with the
board work replaced by fakes. Nothing here converts, places or routes a board (runs/referee/holdout-place/test.md
has a run on dev-pool boards)."""
from __future__ import annotations

import functools
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

from eval import e2e, holdout, place_suite
from eval import holdout_place as hp

SPEC = "router/candidates/placement.json@HEAD"


def _row(board: str, t2: float | None = 1.0, p0: bool = True, t0: bool = True, t1: int = 0, **extra) -> dict:
    tiers = {**e2e.void_tiers([], t2), "T0_integrity_ok": t0, "T1_shorts": t1, "T3_drc_errors": 0,
             "clean_pass": t2 == 1.0}
    return {"board": board, "P0_ok": p0, "placer": None, "router": {"status": "ok"},
            "tiers": tiers if p0 else e2e.void_tiers(["P0", "T0"], 0.0), **extra}


def test_static_filters_in_order():
    ok = {"free": 20, "fixed": 5, "layers": 2}
    assert hp.static_why(ok, ["a", "b"]) is None
    assert hp.static_why({**ok, "layers": 6}, []) == "layers"
    assert hp.static_why({**ok, "layers": 4}, []) is None
    assert hp.static_why({"free": 10, "fixed": 9, "layers": 2}, []) == "footprint range"
    assert hp.static_why({"free": 300, "fixed": 1, "layers": 2}, []) == "footprint range"
    assert hp.static_why({"free": 2, "fixed": 30, "layers": 2}, []) == "free parts under 3"
    assert hp.static_why(ok, ["a", hp.ZERO_UUID]) == "zero uuid"
    assert hp.static_why(ok, ["a"], copper_errors=1) == "input errors"
    assert len(hp.COPPER) == 15 and "clearance" in hp.COPPER and "courtyards_overlap" not in hp.COPPER


def test_finish_saves_both_boards_again_and_takes_the_raw_boards_project_file(tmp_path, monkeypatch):
    from eval import kicad_py

    calls = []

    def run(op, src, dst, timeout=None):
        calls.append((op, Path(src).name, Path(dst).name))
        Path(dst).write_text(Path(src).read_text() + "+saved")
        if Path(src).name == "unrouted.kicad_pcb":
            Path(dst).with_suffix(".kicad_pro").write_text("raw rules")
        return {"ok": True}

    monkeypatch.setattr(kicad_py, "run", run)
    d, raw = tmp_path / "b", tmp_path / "unrouted.kicad_pcb"
    d.mkdir()
    raw.write_text("raw")
    for n in ("input", "reference"):
        (d / f"{n}.kicad_pcb").write_text(n)
        (d / f"{n}.kicad_pro").write_text("stale")
    hp.finish(raw, d)
    assert calls == [("resave", "input.orig.kicad_pcb", "input.kicad_pcb"),
                     ("resave", "reference.orig.kicad_pcb", "reference.kicad_pcb"),
                     ("resave", "unrouted.kicad_pcb", "reference.kicad_pcb")]
    assert (d / "input.kicad_pcb").read_text() == "input+saved"
    assert (d / "input.kicad_pro").read_text() == (d / "reference.kicad_pro").read_text() == "raw rules"
    assert not (d / "raw-save").exists()


def test_keep_rule_routes_once_more_only_after_a_routed_failure():
    calls: list[int] = []

    def runs(*rows):
        def run(n):
            calls.append(n)
            return rows[n - 1]
        return run

    assert hp.keep_rule(runs(_row("a")))[0] is True and calls == [1]
    calls.clear()
    kept, rows = hp.keep_rule(runs(_row("a", t2=0.98), _row("a")))
    assert kept is True and calls == [1, 2] and len(rows) == 2  # one of two
    calls.clear()
    assert hp.keep_rule(runs(_row("a", t2=0.98), _row("a", t1=1)))[0] is False and calls == [1, 2]
    calls.clear()
    assert hp.keep_rule(runs(_row("a", p0=False)))[0] is False and calls == [1]  # P0 routes nothing: no second run


def test_one_board_per_repository_by_footprints():
    recs = [{"board": "a", "repository": "r1", "footprints": 30}, {"board": "b", "repository": "r1", "footprints": 40},
            {"board": "c", "repository": None, "footprints": 25}, {"board": "d", "repository": None, "footprints": 25},
            {"board": "e", "repository": "r2", "footprints": 30}, {"board": "f", "repository": "r2", "footprints": 30}]
    assert [r["board"] for r in hp.one_per_repository(recs)] == ["b", "c", "d", "f"]


def test_repository_reads_the_metadata_source(tmp_path):
    (tmp_path / "metadata.normalized.json").write_text(json.dumps({"source": "https://Example.org/u/Repo/"}))
    assert hp.repository(tmp_path) == "https://example.org/u/repo"
    assert hp.repository(tmp_path / "none") is None


def test_order_is_fixed_and_cut_to_keep():
    ids = [f"b{i:02d}" for i in range(30)]
    full = hp.order(ids, keep=30)
    assert full == hp.order(reversed(ids), keep=30) and sorted(full) == ids and full != ids
    assert hp.order(ids, keep=7) == full[:7] and len(hp.order(ids)) == 30 and hp.KEEP == 40
    assert hp.order(ids, keep=30, seed=hp.ORDER_SEED + 1) != full


def test_placer_command_is_the_form_p1_runs():
    spec = ["uv", "run", "python", "-m", "router.place.placer", "{input}", "{fixed}", "{output}", "--budget-s",
            "{budget_s}", "--seed", "{seed}"]
    cmd = hp.placer_command(spec, place_suite.PLACER_CAP_S, "/venv/python")
    assert cmd == ["/venv/python", "-m", "router.place.placer", "{input}", "{fixed}", "{output}", "--budget-s", "300",
                   "--seed", "0"]
    assert all(a in place_suite.TOKENS for a in cmd if "{" in a)  # eval.place_suite.place fills the rest


def test_lock_conflicts_names_what_head_does_not_pin(monkeypatch):
    locks = {"HEAD:uv.lock": '[[package]]\nname = "a"\nversion = "1"\n[[package]]\nname = "t"\nversion = "2"\n',
             "old:uv.lock": '[[package]]\nname = "a"\nversion = "1"\n',
             "other:uv.lock": '[[package]]\nname = "a"\nversion = "0.9"\n'}
    monkeypatch.setattr(hp.H, "git", lambda *args: locks[args[1]])
    assert hp.lock_conflicts(["old"]) == []  # HEAD only adds packages
    assert hp.lock_conflicts(["old", "other"]) == ["other: a 0.9"]


def test_the_pin_runs_from_a_tree_under_out_with_this_interpreter(tmp_path, monkeypatch):
    seen: dict = {}
    placed = tmp_path / "p.kicad_pcb"
    placed.write_text("(kicad_pcb)\n")

    def tree(commit, eval_commit=None, root=None):
        seen["tree"] = (commit, eval_commit, root)
        return tmp_path / "trees" / "t"

    def run_command(cmd, cwd, limit_s, log):
        seen.update(cmd=cmd, cwd=cwd, limit=limit_s)
        Path(cmd[cmd.index("-m") + 3]).write_text("(kicad_pcb)\n")
        return "ok", 1.0

    monkeypatch.setattr(e2e, "tree", tree)
    monkeypatch.setattr(e2e, "run_command", run_command)
    r = hp.make_route(tmp_path / "trees", "/venv/python")(placed, tmp_path / "w", dict(e2e.INNER_ROUTER))
    pin = e2e.INNER_ROUTER
    assert seen["tree"] == (pin["commit"], pin["eval_commit"], tmp_path / "trees")
    assert seen["cmd"][:3] == ["/venv/python", "-m", "router.fr_keepout"] and seen["cmd"][-2:] == ["300", "0"]
    assert seen["cwd"] == tmp_path / "trees" / "t" and seen["limit"] == 300.0
    assert r["status"] == "ok" and r["routed"] == tmp_path / "w" / "routed.kicad_pcb"


def test_a_p0_failure_is_t2_zero_and_a_t0_failure_in_the_verdict():
    rows = {"candidate": [_row("a"), _row("b", p0=False)], "reference": [_row("a", t2=0.9), _row("b", t1=2)]}
    v = holdout.verdict(rows)
    assert v == {"boards": 2, "candidate": {"mean_t2": 0.5, "t0t1": 1}, "reference": {"mean_t2": 0.95, "t0t1": 1}}
    assert hp.side_counts(rows["candidate"])["P0_fails"] == 1


@pytest.fixture
def fake_run(tmp_path, monkeypatch):
    """main() with the canary gate, the trees, the conversion and the scoring replaced; returns a runner."""
    hold, out = tmp_path / "hold", tmp_path / "out"
    names = ["secret-a", "secret-b", "secret-c", "secret-d"]
    for n in names:
        (hold / n).mkdir(parents=True)
        (hold / n / "unrouted.kicad_pcb").write_text("(kicad_pcb)\n")
    monkeypatch.setenv("PCB_HOLDOUT", str(hold))
    monkeypatch.setenv("PCB_HOLDOUT_OUT", str(out))
    monkeypatch.setenv("PATH", os.environ["PATH"])  # main() puts the uv stand-in first on PATH: undone after
    monkeypatch.setattr(hp, "canary_gate", lambda o: (True, {"total": 12, "flagged": 12, "false_positives": 0}))
    monkeypatch.setattr(hp, "lock_conflicts", lambda commits: [])
    monkeypatch.setattr(hp, "prepare_code", lambda sides, pin, o: None)
    state = {"drop": {"secret-d": "layers"}, "rows": {}, "calls": []}

    def screen(src, d):
        why = state["drop"].get(src.name)
        return {"board": src.name, "ok": why is None, "why": why, "repository": None, "footprints": 30}

    def board_row(bid, cfg, score_fn):
        state["calls"].append((cfg["source"], Path(cfg["out"]).name, bid))
        return dict(state["rows"].get((cfg["source"], bid)) or _row(bid))

    monkeypatch.setattr(hp, "screen", screen)
    monkeypatch.setattr(hp, "board_row", board_row)
    return state, out, names


def test_main_prints_the_line_tools_holdout_reads(fake_run, capsys):
    state, out, names = fake_run
    state["rows"][("reference", "secret-c")] = _row("secret-c", t2=0.9)   # the human placement: routed twice, dropped
    state["rows"][("grid", "secret-a")] = _row("secret-a", p0=False)      # the grid does not fit
    state["rows"][("placer", "secret-b")] = _row("secret-b", t2=0.5)
    assert hp.main(["--candidate", SPEC, "--jobs", "2"]) == 0
    cap = capsys.readouterr()
    lines = cap.out.strip().splitlines()
    assert json.loads(lines[0])["path"] == "placement" and json.loads(lines[0])["reference"] == "grid packing"
    assert json.loads(lines[-1]) == {"boards": 2, "candidate": {"mean_t2": 0.75, "t0t1": 0},
                                     "reference": {"mean_t2": 0.5, "t0t1": 1}}
    f = json.loads(lines[-2])["filters"]
    assert json.loads(lines[-2])["uv_standin"] == {"calls": 0, "failed": 0}  # the self-test is not counted
    assert lines[-2].index('"failed"') < 100  # inside the 240 characters that a plumbing's status shows
    assert os.environ["PATH"].split(os.pathsep)[0] == str(out / "bin") and os.access(out / "bin" / "uv", os.X_OK)
    assert f["dropped_by_screen"] == {"layers": 1} and f["keep_rule"] == {"scored": 3, "routed_twice": 1, "kept": 2,
                                                                         "one_of_two": 0} and f["scored"] == 2
    assert not any(n in cap.out or n in cap.err for n in names)  # no board name leaves the private folder
    assert sorted(c for c in state["calls"] if c[0] == "reference") == [
        ("reference", "filter1", "secret-a"), ("reference", "filter1", "secret-b"),
        ("reference", "filter1", "secret-c"), ("reference", "filter2", "secret-c")]
    assert sorted(c[1:] for c in state["calls"] if c[0] != "reference") == [
        ("candidate", "secret-a"), ("candidate", "secret-b"), ("reference", "secret-a"), ("reference", "secret-b")]
    for name in ("screen.jsonl", "rows-filter.jsonl", "rows-candidate.jsonl", "rows-reference.jsonl", "summary.json"):
        assert (out / name).is_file()


def test_main_without_a_kept_board_gives_no_verdict(fake_run, capsys):
    state, out, names = fake_run
    state["drop"] = {n: "footprint range" for n in names}
    assert hp.main(["--candidate", SPEC]) == 5
    last = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert last["holdout"] == "no board kept" and "candidate" not in last


def test_main_one_sided_harness_exception_gives_no_verdict(fake_run, capsys):
    state, out, names = fake_run
    state["rows"][("grid", "secret-a")] = _row("secret-a", p0=False, harness_exception=True)
    assert hp.main(["--candidate", SPEC]) == 3
    last = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert last["holdout"] == "summary" and last["harness_exceptions"] == {"candidate": 0, "reference": 1}


def test_main_refuses_grid_as_candidate_and_a_foreign_lock(fake_run, monkeypatch, capsys):
    assert hp.main(["--candidate", "grid"]) == 2
    monkeypatch.setattr(hp, "lock_conflicts", lambda commits: ["abc1234: numpy 1.0"])
    assert hp.main(["--candidate", SPEC]) == 2
    assert capsys.readouterr().out == ""


# ---------------------------------------------------------------- the uv stand-in (release h2)

def _uv(tmp_path, monkeypatch, py=sys.executable):
    """The stand-in installed under tmp_path/out. run(*args) calls `uv` as a child process of the run finds it."""
    monkeypatch.setenv("PATH", os.environ["PATH"])  # install_uv_standin edits PATH: undone after the test
    log = hp.install_uv_standin(tmp_path / "out", py)

    def run(*args, **kw):
        return subprocess.run(["uv", *args], env=e2e.child_env(), capture_output=True, text=True, timeout=60, **kw)

    return run, log


def _gone(pid: int) -> bool:
    try:
        return Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0] == "Z"
    except OSError:
        return True


def test_uv_standin_runs_python_under_the_given_interpreter_and_logs_each_call(tmp_path, monkeypatch):
    run, log = _uv(tmp_path, monkeypatch)
    assert os.environ["PATH"].split(os.pathsep)[0] == str(tmp_path / "out" / "bin")
    assert hp.uv_totals(log) == {"calls": 0, "failed": 0}  # no call yet: no file
    r = run("run", "python", "-c", "import sys; print(sys.executable); print(sys.argv[1:])", "a b", "c'd", "$HOME")
    assert r.returncode == 0 and r.stdout.splitlines() == [sys.executable, str(["a b", "c'd", "$HOME"])]
    r = run("run", "python", "-c", "import os; print(os.getcwd())", cwd=tmp_path)  # -m resolves in the caller's cwd
    assert r.returncode == 0 and r.stdout.strip() == str(tmp_path)
    assert run("run", "python", "-c", "raise SystemExit(7)").returncode == 7
    assert log.read_text().split() == ["start", "ok", "start", "ok", "start", "7"]
    assert hp.uv_totals(log) == {"calls": 3, "failed": 1}


REFUSED = [("pip", "install", "x"), ("sync",), ("run", "--with", "x", "python", "-c", "pass"), ("run",), (),
           ("add", "x"), ("run", "python3", "-c", "pass"), ("tool", "run", "x"), ("venv",), ("run", "pytho")]


@pytest.mark.parametrize("args", REFUSED)
def test_uv_standin_refuses_every_other_call_and_starts_nothing(tmp_path, monkeypatch, args):
    marker, py = tmp_path / "ran", tmp_path / "py"
    py.write_text(f"#!/bin/sh\ntouch {marker}\n")
    os.chmod(py, 0o755)
    run, log = _uv(tmp_path, monkeypatch, py=str(py))
    assert run("run", "python").returncode == 0 and marker.exists()  # the marker works: a mapped call starts py
    marker.unlink()
    r = run(*args)
    assert r.returncode == 2 and r.stderr.count("\n") == 1 and "uv stand-in" in r.stderr and not marker.exists()
    assert log.read_text().split() == ["start", "ok", "start", "2"]
    assert hp.uv_totals(log) == {"calls": 2, "failed": 1}


def test_uv_totals_counts_a_call_without_an_end_as_failed(tmp_path):
    log = tmp_path / "uv.log"
    log.write_text("start\nstart\nok\nstart\n1\nstart\n")  # 4 calls: one ok, one exit 1, two without an end
    assert hp.uv_totals(log) == {"calls": 4, "failed": 3}


def test_uv_standin_killed_with_its_group_leaves_no_process_and_counts_as_failed(tmp_path, monkeypatch):
    """As a candidate's own time limit does it (router/search/place_search.py _run: a new session, killpg)."""
    run, log = _uv(tmp_path, monkeypatch)
    pidfile = tmp_path / "pid"
    code = f"import os, time; open({str(pidfile)!r}, 'w').write(str(os.getpid())); time.sleep(60)"
    p = subprocess.Popen(["uv", "run", "python", "-c", code], env=e2e.child_env(), start_new_session=True)
    t0 = time.monotonic()
    while not (pidfile.is_file() and pidfile.read_text()) and time.monotonic() - t0 < 30:
        time.sleep(0.05)
    child = int(pidfile.read_text())
    assert child != p.pid and not _gone(child)
    os.killpg(p.pid, signal.SIGKILL)
    p.wait()
    t0 = time.monotonic()
    while not _gone(child) and time.monotonic() - t0 < 10:
        time.sleep(0.05)
    assert _gone(child)
    assert log.read_text().split() == ["start"] and hp.uv_totals(log) == {"calls": 1, "failed": 1}


def test_a_candidates_own_start_reaches_the_stand_in_through_the_runners_command(tmp_path, monkeypatch):
    """The runner starts the spec's command with eval.e2e.run_command; the command starts `uv run python` itself
    with a copy of its environment in a new session, as joint-search-v2 starts its trial routings."""
    run, log = _uv(tmp_path, monkeypatch)
    inner = ("import os, subprocess, sys; env = {k: v for k, v in os.environ.items() if k != 'VIRTUAL_ENV'}; "
             "r = [subprocess.run(['uv', 'run', 'python', '-c', f'raise SystemExit({c})'], env=env, "
             "start_new_session=True).returncode for c in (0, 0, 3)]; print(r); sys.exit(0 if r == [0, 0, 3] else 1)")
    status, _ = e2e.run_command(hp.placer_command(["uv", "run", "python", "-c", inner], 300, sys.executable),
                                tmp_path, 60, tmp_path / "placer.log")
    assert status == "ok", (tmp_path / "placer.log").read_text()
    assert hp.uv_totals(log) == {"calls": 3, "failed": 1}  # the spec's own command is mapped, not counted


def test_uv_standin_selftest_tells_the_stand_in_from_another_uv(tmp_path, monkeypatch):
    run, log = _uv(tmp_path, monkeypatch)
    assert hp.uv_standin_works(log) and not log.exists()  # its own call is not counted
    assert hp.uv_totals(log) == {"calls": 0, "failed": 0}
    other, standin = tmp_path / "other", tmp_path / "out" / "bin"
    other.mkdir()
    (other / "uv").write_text("#!/bin/sh\necho uv-standin-ok\n")  # answers the same, keeps no log
    os.chmod(other / "uv", 0o755)
    monkeypatch.setenv("PATH", f"{other}{os.pathsep}{standin}")  # another uv comes first
    assert not hp.uv_standin_works(log)
    monkeypatch.setenv("PATH", f"{standin}{os.pathsep}{other}")
    assert hp.uv_standin_works(log)
    os.chmod(standin / "uv", 0o644)  # as in a folder that forbids execution: the next uv on PATH runs
    assert not hp.uv_standin_works(log)
    monkeypatch.setenv("PATH", str(standin))  # and no uv at all
    assert not hp.uv_standin_works(log)


def test_main_stops_before_its_start_line_when_the_stand_in_is_not_the_uv_found(fake_run, monkeypatch, capsys):
    monkeypatch.setattr(hp, "uv_standin_works", lambda log: False)
    assert hp.main(["--candidate", SPEC]) == 2
    assert capsys.readouterr().out == ""


def test_the_lock_check_stays_in_front_of_the_stand_in(fake_run, monkeypatch):
    state, out, names = fake_run
    monkeypatch.setattr(hp, "lock_conflicts", lambda commits: ["abc1234: numpy 1.0"])
    assert hp.main(["--candidate", SPEC]) == 2
    assert not (out / "bin").exists() and str(out / "bin") not in os.environ["PATH"]


def test_the_docstring_example_names_version_2s_spec():
    assert "joint-search.json@e1d8e17" in hp.__doc__ and "4caa5f9" not in hp.__doc__


# ---------------------------------------------------------------- e8, width form C (pcb-n0h7 S7a; REVIEW
# c20261014-145507 R19, R22, R24): the input's rule files before P0, the form line, a neck file stops the run

@pytest.fixture(scope="module")
def p0fx(tmp_path_factory):
    from eval.tests import p0_fixtures

    return p0_fixtures.build(tmp_path_factory.mktemp("p0hidden"))


def _thin_placer_case(fx: dict, tmp: Path, make, monkeypatch) -> tuple[dict, dict]:
    """The human placement as a placer's board with a thinner .kicad_pro (every class width halved) and a
    .kicad_dru of its own, scored by make(e2e.score) with a copying router and the real P0 and tiers()."""
    import hashlib
    import shutil

    inp = Path(fx["cases"]["input"])
    placed = tmp / "placer" / "placed.kicad_pcb"
    placed.parent.mkdir(parents=True)
    shutil.copyfile(fx["cases"]["reference"], placed)
    pro = json.loads(inp.with_suffix(".kicad_pro").read_text())
    for c in pro["net_settings"]["classes"]:
        c["track_width"] = round(float(c.get("track_width") or 0.25) / 2, 4)
    placed.with_suffix(".kicad_pro").write_text(json.dumps(pro, indent=2))
    placed.with_suffix(".kicad_dru").write_text("(version 1)\n")
    seen: dict = {}
    real = e2e.metrics.tiers

    def tiers(p, routed, **k):
        seen.update(pro=hashlib.sha256(Path(p).with_suffix(".kicad_pro").read_bytes()).hexdigest(),
                    dru=Path(p).with_suffix(".kicad_dru").is_file())
        return real(p, routed, **k)

    def route(p, work, pin):
        out = work / "routed.kicad_pcb"
        shutil.copyfile(p, out)
        return {"status": "ok", "wall_s": 1.0, "routed": out}

    monkeypatch.setattr(e2e.metrics, "tiers", tiers)
    monkeypatch.setattr(e2e, "keep_routed_drc", lambda *a, **k: None)
    score = make(functools.partial(e2e.score, route_fn=route))
    row = score(inp, fx["fixed"], placed, tmp / "work", pin=None, void_reason=None)
    return row, {**seen, "want_pro": hashlib.sha256(inp.with_suffix(".kicad_pro").read_bytes()).hexdigest(),
                 "want_dru": inp.with_suffix(".kicad_dru").is_file()}


def test_a_placer_with_a_thinner_rule_file_passes_p0_on_the_hidden_path_and_is_scored_with_the_input_s(
        p0fx, tmp_path, monkeypatch):
    row, seen = _thin_placer_case(p0fx, tmp_path, hp.hidden_score, monkeypatch)
    assert row["P0_ok"] is True, row["P0_reasons"]
    assert seen["pro"] == seen["want_pro"] and seen["dru"] == seen["want_dru"]  # the input's files, not the placer's
    d = row["tiers"]["detail"]
    assert d["track_width_limit"] == "1B" and d["neck_check"] is False  # form C: own widths, no neck file


def test_without_the_hidden_call_the_same_placer_fails_p0(p0fx, tmp_path, monkeypatch):
    """The other way (REVIEW c20261014-141430 FINDING A): e2e.score alone compares the placer's rule file in P0."""
    row, seen = _thin_placer_case(p0fx, tmp_path, lambda f: f, monkeypatch)
    assert row["P0_ok"] is False and any(".kicad_pro" in r for r in row["P0_reasons"]) and "pro" not in seen


def _with_detail(monkeypatch, detail_of):
    plain = hp.board_row

    def board_row(bid, cfg, score_fn):
        r = plain(bid, cfg, score_fn)
        r["tiers"] = {**r["tiers"], "detail": detail_of(cfg["source"], bid)}
        return r

    monkeypatch.setattr(hp, "board_row", board_row)


def test_main_summary_carries_width_form_c_with_its_counts(fake_run, monkeypatch, capsys):
    _with_detail(monkeypatch, lambda source, bid: {"neck_check": False, "track_width_limit": "1B"})
    assert hp.main(["--candidate", SPEC]) == 0
    lines = capsys.readouterr().out.strip().splitlines()
    v, summary = json.loads(lines[-1]), json.loads(lines[-2])
    n = 2 * v["boards"]
    assert summary["width_form"] == {"form": "C", "rows": n, "scored": n, "neck_check_false": n, "limit_1B": n,
                                     "neck_files": 0, "ok": True}
    assert '"ok": true' in lines[-2][:240] and "filters" in summary  # tools/holdout's 240 characters, its filters


def test_main_a_row_with_limit_1a_ends_without_a_verdict(fake_run, monkeypatch, capsys):
    _with_detail(monkeypatch, lambda source, bid: {"neck_check": False,
                                                   "track_width_limit": "1A" if bid == "secret-b" else "1B"})
    assert hp.main(["--candidate", SPEC]) == holdout.WIDTH_FORM_EXIT
    last = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert last["holdout"] == "summary" and last["width_form"]["ok"] is False and "candidate" in last


def test_main_the_neck_check_on_in_a_row_ends_without_a_verdict(fake_run, monkeypatch, capsys):
    _with_detail(monkeypatch, lambda source, bid: {"neck_check": source == "placer", "track_width_limit": "1B"})
    assert hp.main(["--candidate", SPEC]) == holdout.WIDTH_FORM_EXIT
    last = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert last["holdout"] == "summary" and last["width_form"]["ok"] is False


def test_main_stops_before_routing_on_a_hidden_board_with_a_neck_file(fake_run, monkeypatch, capsys):
    state, out, names = fake_run
    plain = hp.screen

    def screen(src, d):
        if src.name == "secret-b":
            d.mkdir(parents=True, exist_ok=True)
            (d / "input.necks.json").write_text('{"neck_nets": []}\n')
        return plain(src, d)

    monkeypatch.setattr(hp, "screen", screen)
    assert hp.main(["--candidate", SPEC]) == holdout.WIDTH_FORM_EXIT
    last = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert last == {"holdout": "width form C broken", "neck_files": 1} and not state["calls"]
