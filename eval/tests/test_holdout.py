"""eval/holdout.py: the hidden test's runner prints tools/holdout's verdict line from the harness's own scoring."""
import json
import subprocess
from pathlib import Path

from eval import holdout, run_canaries, run_suite, sexpr
from eval.tests.conftest import BOARD, strip_tracks

ROOT = Path(__file__).resolve().parents[2]


def row(board, t0=True, t1=0, t2=1.0, status="ok"):
    t = run_suite.error_row("x") if status != "ok" else {
        "T0_integrity_ok": t0, "T1_shorts": t1, "T2_legal_completion": t2, "T3_drc_errors": 0,
        "T4_constraint_violations": None, "T5_wl_ratio": 1.0, "T5_vias": 0, "T5_runtime_s": 1.0,
        "clean_pass": bool(t0 and t1 == 0 and t2 == 1.0), "flags": [], "detail": {}}
    return {"board": board, "seed": 0, "status": status, "tiers": t}


def test_side_stats_counts_errors_as_zero_t2_and_t0_failures():
    rows = [row("a"), row("b", status="timeout"), row("c", t1=2, t2=0.5), row("d", t0=False, t2=1.0)]
    s = holdout.side_stats(rows)
    assert s == {"mean_t2": round((1.0 + 0.0 + 0.5 + 1.0) / 4, 6), "t0t1": 3}


def test_verdict_has_the_shape_tools_holdout_reads():
    v = holdout.verdict({"candidate": [row("a"), row("b", t2=0.0)], "reference": [row("a"), row("b")]})
    assert v == {"boards": 2, "candidate": {"mean_t2": 0.5, "t0t1": 0}, "reference": {"mean_t2": 1.0, "t0t1": 0}}


def test_python_commands_run_under_this_interpreter():
    assert holdout.command(["uv", "run", "python", "-m", "x", "{input}"], "/py") == ["/py", "-m", "x", "{input}"]
    assert holdout.command(["python3", "a.py"], "/py") == ["/py", "a.py"]
    assert holdout.command(["/bin/router", "{input}"], "/py") == ["/bin/router", "{input}"]


def test_system_python3_switches_to_the_venv():
    """tools/holdout starts `python3 eval/holdout.py`: the system Python has no shapely, so the script re-executes."""
    r = subprocess.run(["/usr/bin/python3", "eval/holdout.py", "--help"], cwd=ROOT, capture_output=True, text=True,
                       timeout=60)
    assert r.returncode == 0 and r.stdout.startswith("usage:"), r.stderr[-1000:]
    r = subprocess.run(["/usr/bin/python3", "eval/holdout.py", "--candidate", "x", "--reference", "y"], cwd=ROOT,
                       capture_output=True, text=True, timeout=60, env={"PATH": "/usr/bin:/bin"})
    assert r.returncode == 2 and "PCB_HOLDOUT is not set" in r.stderr


def test_resolve_reads_the_spec_as_committed():
    s = holdout.resolve("eval/baselines/null.json@HEAD")
    assert s["name"] == "null-router" and len(s["commit"]) == 40
    assert holdout.resolve("router/candidates/fr-keepout.json")["name"].startswith("fr-keepout@v")


def test_end_to_end_null_vs_null_with_a_broken_board(tmp_path, monkeypatch, capsys):
    """Two board folders: a stripped KiCad 9 demo and an unreadable file (prep fails: an error for both sides)."""
    hold, out = tmp_path / "hold", tmp_path / "out"
    good, bad = hold / "a-demo", hold / "b-broken"
    good.mkdir(parents=True)
    bad.mkdir()
    tree = sexpr.parse_file(BOARD)
    strip_tracks(tree)
    (good / "unrouted.kicad_pcb").write_text(sexpr.dump(tree))
    (bad / "unrouted.kicad_pcb").write_text("(kicad_pcb (version 20171130) (broken\n")
    monkeypatch.setenv("PCB_HOLDOUT", str(hold))
    monkeypatch.setenv("PCB_HOLDOUT_OUT", str(out))
    monkeypatch.setattr(run_canaries, "run", lambda d: {"total": 19, "flagged": 19, "false_positives": 0})  # own test
    rc = holdout.main(["--candidate", "eval/baselines/null.json@HEAD", "--reference", "eval/baselines/null.json",
                       "--budget", "60", "--jobs", "2"])
    lines = [ln for ln in capsys.readouterr().out.splitlines() if ln.strip()]
    assert rc == 0, lines
    start, summary, v = (json.loads(ln) for ln in lines[-3:])
    assert start["holdout"] == "start" and start["boards"] == 2 and start["candidate"].startswith("null-router ")
    assert summary["prep_failed"] == 1 and summary["candidate"]["errors"] == 1
    # null copies the input: T0 ok, T1 0 on the good board (its zone fills already join some pads, so T2 > 0, as
    # on the hidden boards, which keep their zones); the broken board is an error (T0 false, T2 0) for both sides
    rows = [json.loads(ln) for ln in (out / "rows-candidate.jsonl").read_text().splitlines()]
    assert [r["board"] for r in rows] == ["a-demo", "b-broken"]
    assert rows[0]["tiers"]["T0_integrity_ok"] is True and rows[0]["tiers"]["T1_shorts"] == 0
    assert rows[1]["status"] == "prep-failed" and rows[1]["tiers"]["T2_legal_completion"] is None
    t2 = rows[0]["tiers"]["T2_legal_completion"]
    assert 0 <= t2 < 1
    assert v == {"boards": 2, "candidate": {"mean_t2": round(t2 / 2, 6), "t0t1": 1},
                 "reference": {"mean_t2": round(t2 / 2, 6), "t0t1": 1}}
    assert (out / "boards" / "a-demo" / "input.kicad_pro").exists()
    trees = list((out / "trees").iterdir())
    assert len(trees) == 1 and (trees[0] / "router").is_dir() and (trees[0] / "eval" / "metrics.py").exists()


def test_failed_canary_gate_gives_no_verdict(tmp_path, monkeypatch, capsys):
    (tmp_path / "hold" / "a").mkdir(parents=True)
    (tmp_path / "hold" / "a" / "unrouted.kicad_pcb").write_text("(kicad_pcb)\n")
    monkeypatch.setenv("PCB_HOLDOUT", str(tmp_path / "hold"))
    monkeypatch.setenv("PCB_HOLDOUT_OUT", str(tmp_path / "out"))
    monkeypatch.setattr(run_canaries, "run", lambda d: {"total": 19, "flagged": 18, "false_positives": 0})
    rc = holdout.main(["--candidate", "eval/baselines/null.json", "--reference", "eval/baselines/null.json"])
    assert rc == 4 and '"canary gate failed"' in capsys.readouterr().out.splitlines()[-1]
    assert not (tmp_path / "out" / "boards").exists()
