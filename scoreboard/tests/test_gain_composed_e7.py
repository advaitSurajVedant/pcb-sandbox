"""gain_composed_e7.py on made-up folders and rows (pcb-c1ii, the lead's cases 6 to 9 of TOOLS HALF NOW, and the
stops). Every tree is built by make(): 6 boards, 2 waves of 3, a reference with 3 stored runs (every T2 .8), two
placer passes checked by placed_check.py itself, and the candidate's fresh runs on the changed boards' waves."""
import importlib.util
import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


def _load(name: str):
    spec = importlib.util.spec_from_file_location(f"_t_{name}", ROOT / "scoreboard/tools" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


T = _load("gain_composed_e7")
PC, G, V2 = T.PC, T.G, T.V2
PIN, S, COMMIT = "f5d8428", "s-suite", "c0ffee1"
IDS = ["b1", "b2", "b3", "b4", "b5", "b6"]
WAVES = {"1": ["b1", "b2", "b3"], "2": ["b4", "b5", "b6"]}
BANNED = ("rule1", "rule2", "rule3", "rule 1", "rule 2", "rule 3", "rise", "threshold", "line_gain", "verdict",
          "newly", "floor", "holds")
MISS_KEYS = {"generated_by", "task", "suite", "suite_sha256", "n", "evaluator", "scorer", "inner_router", "rules",
             "reference", "candidate", "mode", "check", "changed", "waves", "companions", "candidate_runs", "drift",
             "word"}


def old(b: str) -> bytes:
    return b"OLD " + b.encode()


def new(b: str) -> bytes:
    return b"NEW " + b.encode()


def row(b, t2=0.8, clean=False, p0=True, t0=True, t1=0, placed=None, error=None):
    tiers = {"T2_legal_completion": t2, "clean_pass": clean, "T0_integrity_ok": t0, "T1_shorts": t1, "T3_drc_errors": 0}
    if error:
        tiers["detail"] = {"error": error}
    return {"board": b, "P0_ok": p0, "scorer": "p1", "evaluator": "e7", "inner_router": {"commit": PIN}, "tiers": tiers,
            "sha256": {"placed": placed}, "placer": {"status": "ok", "wall_s": 1.0},
            "router": {"status": "ok", "wall_s": 2.0}, "load": [1.0, 1.0, 1.0]}


def folder(d: Path, b: str, placed: bytes):
    p = d / b / "place"
    p.mkdir(parents=True)
    (p / "input.kicad_pcb").write_bytes(b"INPUT " + b.encode())
    (p / "fixed.json").write_bytes(b"[]")
    (p / "placed.kicad_pcb").write_bytes(placed)
    (p / "placed.kicad_pro").write_bytes(b"PRO")
    shutil.copyfile(p / "placed.kicad_pcb", d / b / "placed.kicad_pcb")
    shutil.copyfile(p / "placed.kicad_pro", d / b / "placed.kicad_pro")


def write_run(t: Path, run: str, rows: dict, placed: dict, commit: str, suite_sha: str):
    d = t / "runs/eval" / run / S
    for b in rows:
        folder(d, b, placed[b])
    (d / "rows.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows.values()))
    (d / "meta.json").write_text(json.dumps({"key": {"scorer": "p1", "inner_router": {"commit": PIN}, "source": "placer",
                                                     "manifest_sha256": suite_sha, "commit": commit + "0000",
                                                     "cmd": ["place", "--x"]}}))


def make(t: Path, changed=("b1",), ref_over=None, fresh_over=None, fresh_bytes=None, full=False, bar=False) -> dict:
    """ref_over / fresh_over: {(run index, board): row() keywords}; fresh_bytes: {(run index, board): placed bytes}."""
    ref_over, fresh_over, fresh_bytes = ref_over or {}, fresh_over or {}, fresh_bytes or {}
    t.mkdir(parents=True, exist_ok=True)
    (t / "suite.json").write_text(json.dumps({"ids": IDS}))
    suite_sha = T.sha((t / "suite.json").read_bytes())
    ref = []
    for i in range(3):
        rows = {b: row(b, **dict({"placed": T.sha(old(b))}, **ref_over.get((i, b), {}))) for b in IDS}
        write_run(t, f"ref-r{i + 1}", rows, {b: old(b) for b in IDS}, "aaaaaaa", suite_sha)
        ref.append(rows)
    boards = {}
    for b in IDS:
        tt = [G.t2(r[b]) for r in ref]
        boards[b] = {"T2": sum(tt) / 3, "T2_by_run": [round(x, 6) for x in tt], "T2_spread": round(T.sd(tt), 6),
                     "clean_by_run": [G.clean(r[b]) for r in ref]}
    runs = [{"id": f"ref-r{i + 1}",
             "rows_sha256": T.sha((t / "runs/eval" / f"ref-r{i + 1}" / S / "rows.jsonl").read_bytes())} for i in range(3)]
    (t / "noise.json").write_text(json.dumps({
        "suite_sha256": suite_sha, "groups": {"real": {"noise_floor": 0.005}}, "floors": {"champion_grid": 0.005},
        "line_best": {"placer_commit": "aaaaaaa", "runs": runs, "boards": boards}}))
    (t / "bar.json").write_text(json.dumps({"suite_sha256": suite_sha, "runs": runs, "boards": {
        b: {"T2": x["T2"], "T2_by_run": x["T2_by_run"]} for b, x in boards.items()}}))
    (t / "plan.json").write_text(json.dumps({"waves": WAVES}))
    for name in ("passA", "passB"):
        for b in IDS:
            folder(t / name, b, new(b) if b in changed else old(b))
            (t / name / b / "place_status.json").write_text(json.dumps({"status": "ok"}))
    stored = [x for i in range(3) for x in ("--stored", str(t / "runs/eval" / f"ref-r{i + 1}" / S))]
    assert PC.main(["--manifest", str(t / "suite.json"), "--pass", f"A={t / 'passA'}", "--pass", f"B={t / 'passB'}",
                    *stored, "--out", str(t / "check.json")]) == 0
    chk = json.loads((t / "check.json").read_text())
    assert chk["changed"] == sorted(changed)
    wave_boards = IDS if full else [b for w in WAVES.values() if set(w) & set(changed) for b in w]
    cand_runs = [f"cand-c{i + 1}" for i in range(3)] if wave_boards else []
    for i, run in enumerate(cand_runs):
        rows, placed = {}, {}
        for b in wave_boards:
            mine = new(b) if b in changed else old(b)
            placed[b] = fresh_bytes.get((i, b), mine)
            kw = {"placed": T.sha(mine)}
            if b in changed:
                kw["t2"] = 0.92
            kw.update(fresh_over.get((i, b), {}))
            rows[b] = row(b, **kw)
        write_run(t, run, rows, placed, COMMIT, suite_sha)
        (t / f"{run}.record.json").write_text(json.dumps({"waves": {"1": {"loaded": False, "tree_rule_ok": True}}}))
    (t / "rules.md").write_text("RULES (made-up)\n")
    cfg = {"task": "made-up", "suite": S, "suite_file": "suite.json", "suite_sha256": suite_sha, "n": 6, "pin": PIN,
           "noise": "noise.json",
           "reference": {"id": "ref", "kind": "bar" if bar else "line_best", "file": "bar.json" if bar else "noise.json",
                         "runs": ["ref-r1", "ref-r2", "ref-r3"]},
           "candidate": {"id": "cand", "commit": COMMIT, "runs": cand_runs, "cmd": ["place", "--x"]},
           "check": None if full else "check.json", "changed_sha256": chk["changed_sha256"], "plan": "plan.json",
           "records": {r: f"{r}.record.json" for r in cand_runs}, "rules": {"text": "rules.md", "record": "rules.json"},
           "vs": "ref (made-up)", "out": "out/word.json"}
    (t / "cfg.json").write_text(json.dumps(cfg))
    return cfg


def run(t: Path, capsys, *extra):
    capsys.readouterr()
    rc = T.main([str(t / "cfg.json"), "--root", str(t), *extra])
    text = capsys.readouterr().out
    return rc, json.loads(text), text


def ready(t: Path, capsys, **kw) -> dict:
    cfg = make(t, **kw)
    assert run(t, capsys, "--rules")[0] == 0
    return cfg


def written(t: Path) -> dict:
    return json.loads((t / "out/word.json").read_text())


def every_run(board: str, **kw) -> dict:
    return {(i, board): dict(kw) for i in range(3)}


# ---- case 7: no miss; the composed rows and two hand-computed words


def test_compose_takes_reference_rows_on_standing_boards_and_fresh_rows_on_changed_ones():
    ref = [{b: {"side": "ref", "run": i, "board": b} for b in IDS} for i in range(3)]
    fresh = [{b: {"side": "fresh", "run": i, "board": b} for b in WAVES["1"]} for i in range(3)]
    comp = T.compose(IDS, ["b1"], ref, fresh)
    assert len(comp) == 3
    for i in range(3):
        assert comp[i]["b1"] is fresh[i]["b1"]
        assert all(comp[i][b] is ref[i][b] for b in IDS if b != "b1")   # the companions b2, b3 too


def test_case7_yes_by_hand(tmp_path, capsys):
    # reference .8 on 6 boards; b1 fresh .92 x 3: mean .82, rise .12 / 6 = .02 against max(.005, min(.01, .2 / 4)) = .01
    ready(tmp_path, capsys, fresh_over=every_run("b2", t2=0.81))   # a companion inside its bound, never a row
    rc, s, _ = run(tmp_path, capsys)
    assert rc == 0 and s["mode"] == "composed" and s["changed"] == ["b1"] and s["companions"] == ["b2", "b3"]
    assert s["line_gain"]["verdict"] == "yes" and s["line_gain"]["rule"].startswith("rule 1 and rule 3 (")
    assert s["line_gain"]["vs"] == "ref (made-up)" and s["rules_that_hold"] == ["rule 1", "rule 3"]
    assert s["rule1"] == {"holds": True, "rise": 0.02, "threshold": 0.01, "bar_mean_T2": 0.8, "candidate_mean_T2": 0.82}
    assert s["rule3"] == {"up": ["b1"], "fall_beyond_bound": []} and s["drift_ok"] is True
    rep = written(tmp_path)
    assert rep["per_board"]["b1"]["candidate_T2_by_run"] == [0.92] * 3 and rep["per_board"]["b1"]["diff"] == 0.12
    for b in IDS[1:]:   # standing boards, the companion b2 with its fresh .81 included: the reference's own rows
        assert rep["per_board"][b]["candidate_T2_by_run"] == [0.8] * 3 and rep["per_board"][b]["diff"] == 0.0
    assert rep["own_floor"] is None and rep["drift"]["witnessed"] is True and len(rep["composed_rows_sha256"]) == 3


def test_case7_no_by_hand(tmp_path, capsys):
    # b1 fresh .83 x 3: rise .03 / 6 = .005 < .01; up by .03 < .10; no board newly clean
    ready(tmp_path, capsys, fresh_over=every_run("b1", t2=0.83))
    rc, s, _ = run(tmp_path, capsys)
    assert rc == 0 and s["line_gain"]["verdict"] == "no" and s["line_gain"]["rule"].startswith("no gain rule holds (")
    assert s["rule1"]["holds"] is False and s["rule1"]["rise"] == 0.005 and s["rules_that_hold"] == []


def test_fall_beyond_the_bound_is_final_and_only_rule_3_loses_it(tmp_path, capsys):
    # b1 rises .12, b4 falls .06 (bound .03): rise (.12 - .06) / 6 = .01 holds rule 1; rule 3 does not hold
    ready(tmp_path, capsys, changed=("b1", "b4"), fresh_over=every_run("b4", t2=0.74))
    rc, s, _ = run(tmp_path, capsys)
    assert rc == 0 and s["rules_that_hold"] == ["rule 1"] and s["line_gain"]["verdict"] == "yes"
    assert s["rule3"]["up"] == ["b1"] and s["rule3"]["fall_beyond_bound"] == [["b4", 0.06, 0.03]]


def test_rule_2_is_read_on_the_changed_boards_only(tmp_path, capsys):
    # b1 and b4 become clean with T2 unchanged; the standing board b2 is clean in the reference's run 1 only
    over = {**every_run("b1", t2=0.8, clean=True), **every_run("b4", t2=0.8, clean=True)}
    ready(tmp_path, capsys, changed=("b1", "b4"), fresh_over=over, ref_over={(0, "b2"): {"clean": True}})
    rc, s, _ = run(tmp_path, capsys)
    assert rc == 0 and s["companions"] == ["b2", "b3", "b5", "b6"]
    assert s["rules_that_hold"] == ["rule 2"] and s["rule2"] == {"newly_clean": ["b1", "b4"], "lost": []}
    rep = written(tmp_path)
    assert rep["standing_flip_boards_not_read_by_rule2"] == ["b2"]
    # the trap this avoids: gain() over all boards counts the standing flip board as lost
    sha = rep["suite_sha256"]
    ref = [T.read_rows(tmp_path, S, f"ref-r{i}", PIN, sha)[0] for i in (1, 2, 3)]
    fresh = [T.read_rows(tmp_path, S, f"cand-c{i}", PIN, sha)[0] for i in (1, 2, 3)]
    bar = {b: {"T2": 0.8, "T2_by_run": [0.8] * 3, "clean_by_run": [G.clean(r[b]) for r in ref]} for b in IDS}
    allb = G.gain(IDS, bar, {b: 0.0 for b in IDS}, T.compose(IDS, ["b1", "b4"], ref, fresh), 0.005)["rule2"]
    assert allb["clean_on_bar_in_any_run_not_on_candidate_3_of_3"] == ["b2"] and allb["holds"] is False


# ---- case 6: a companion miss prints the drift table and no Gain-rule number


@pytest.mark.parametrize("kw, board", [
    (dict(fresh_over=every_run("b2", t2=0.70)), "b2"),                  # below, by .10 against a bound of .03
    (dict(fresh_over=every_run("b3", t2=0.95)), "b3"),                  # above: either side
    (dict(fresh_bytes={(1, "b3"): b"MOVED"}), "b3"),                    # the placed board of one fresh run
    (dict(fresh_over={(2, "b2"): {"placed": "0" * 64}}), "b2"),         # the row's own placed hash
    (dict(fresh_over=every_run("b2", p0=False)), "b2"),                 # a companion that fails P0 counts T2 = 0
])
def test_case6_companion_miss_gives_no_gain_number(tmp_path, capsys, kw, board):
    ready(tmp_path, capsys, **kw)   # b1's fresh rows are .92: without the miss this is the yes of case 7
    rc, s, text = run(tmp_path, capsys)
    assert rc == 3 and set(s) == {"mode", "candidate", "drift", "word", "written"}
    assert s["drift"]["ok"] is False and s["drift"]["miss"] == [board] and "3 full runs alone" in s["word"]
    assert {x["board"] for x in s["drift"]["table"]} == {"b2", "b3"}    # companions only, never the changed board
    file_text = (tmp_path / "out/word.json").read_text()
    for token in BANNED:
        assert token not in text and token not in file_text, token
    assert set(json.loads(file_text)) == MISS_KEYS
    rc, s, text = run(tmp_path, capsys, "--check")
    assert rc == 3 and s["check"] == "same" and not any(token in text for token in BANNED)


def test_case6_control_the_same_tree_without_the_miss_prints_the_numbers(tmp_path, capsys):
    ready(tmp_path, capsys)
    rc, s, text = run(tmp_path, capsys)
    assert rc == 0 and "line_gain" in text and "threshold" in text and "rise" in text


def test_drift_bound_within_is_inside_and_the_table_is_by_hand(tmp_path, capsys):
    ready(tmp_path / "in", capsys, fresh_over=every_run("b2", t2=0.77))       # .03 below: equal to the bound
    assert run(tmp_path / "in", capsys)[0] == 0
    ready(tmp_path / "out", capsys, fresh_over=every_run("b2", t2=0.7699))    # just beyond it
    rc, s, _ = run(tmp_path / "out", capsys)
    r = {x["board"]: x for x in s["drift"]["table"]}["b2"]
    assert rc == 3 and (r["stored_mean_T2"], r["fresh_mean_T2"], r["diff"], r["bound"]) == (0.8, 0.7699, -0.0301, 0.03)
    assert r["inside_bound"] is False and r["placed_as_in_the_check"] is True


def test_drift_bound_grows_with_the_reference_spread(tmp_path, capsys):
    # b2's stored T2 .7, .8, .9: spread .1, bound .3; fresh .55 x 3 is .25 below the stored mean: inside
    ref_over = {(0, "b2"): {"t2": 0.7}, (2, "b2"): {"t2": 0.9}}
    ready(tmp_path, capsys, ref_over=ref_over, fresh_over=every_run("b2", t2=0.55))
    assert run(tmp_path, capsys)[0] == 0
    r = {x["board"]: x for x in written(tmp_path)["drift"]["table"]}["b2"]
    assert r["bound"] == 0.3 and r["diff"] == -0.25 and r["ok"] is True


def test_the_drift_check_comes_before_any_gain_rule_in_the_source():
    src = (ROOT / "scoreboard/tools/gain_composed_e7.py").read_text()
    body = src[src.index("# CONDITION B: the drift check FIRST"):]
    assert 0 < body.index("dr = drift(") < body.index('if not dr["ok"]:') < body.index("comp = compose(")
    assert body.index("comp = compose(") < body.index("G.gain(") and "G.gain(" not in src[src.index("chk, changed, chk_sha"):src.index("# CONDITION B")]


# ---- case 8: the guard is read on the fresh rows of the changed boards only


def test_case8_a_standing_rows_own_failure_is_not_read(tmp_path, capsys):
    ready(tmp_path, capsys, ref_over={(1, "b5"): {"t1": 1}})   # b5 stands; its reference run 2 has a short
    rc, s, _ = run(tmp_path, capsys)
    assert rc == 0 and s["line_gain"]["verdict"] == "yes" and set(s["guard"].values()) == {0}
    # the trap: the same guard over every composed row calls the standing row's short new
    sha = written(tmp_path)["suite_sha256"]
    ref = [T.read_rows(tmp_path, S, f"ref-r{i}", PIN, sha)[0] for i in (1, 2, 3)]
    fresh = [T.read_rows(tmp_path, S, f"cand-c{i}", PIN, sha)[0] for i in (1, 2, 3)]
    trap = V2.new_failures(IDS, ref, T.compose(IDS, ["b1"], ref, fresh))
    assert [(e["run"], e["board"]) for e in trap["new_T1"]] == [(2, "b5")]


@pytest.mark.parametrize("fresh_over, ref_over, verdict, rule, counts", [
    ({(2, "b1"): {"t1": 2}}, {}, "no", "guard: a new T0 or T1 failure on a fresh row of cand", {"new_T1": 1}),
    ({(0, "b1"): {"t0": False}}, {}, "no", "guard: a new T0 or T1 failure on a fresh row of cand", {"new_T0": 1}),
    (every_run("b1", t1=1), every_run("b1", t1=3), "yes", "rule 1 and rule 3 (", {"not_new": 3}),   # not new
    ({(0, "b1"): {"t1": 1}}, {(0, "b1"): {"t1": 3}, (1, "b1"): {"t1": 3}}, "no", "guard: a new T0 or T1", {"new_T1": 1}),
    ({(0, "b1"): {"p0": False}}, {}, "no", "guard: a P0 failure on a fresh row of cand", {"P0": 1}),
    ({(1, "b1"): {"error": "did not converge"}}, {}, "no", "guard: an error row on a fresh row of cand", {"error_rows": 1}),
    ({(0, "b2"): {"t1": 5}, (1, "b3"): {"t0": False}}, {}, "yes", "rule 1 and rule 3 (", {}),   # companions: not read
])
def test_case8_guard_words(tmp_path, capsys, fresh_over, ref_over, verdict, rule, counts):
    ready(tmp_path, capsys, fresh_over=fresh_over, ref_over=ref_over)
    rc, s, _ = run(tmp_path, capsys)
    assert rc == 0 and s["line_gain"]["verdict"] == verdict and s["line_gain"]["rule"].startswith(rule)
    assert {k: v for k, v in s["guard"].items() if v} == counts


# ---- case 9: an empty changed list


def test_case9_empty_changed_list(tmp_path, capsys):
    cfg = ready(tmp_path, capsys, changed=())
    assert cfg["candidate"]["runs"] == [] and not list((tmp_path / "runs/eval").glob("cand-*"))
    rc, s, _ = run(tmp_path, capsys)
    assert rc == 0 and s["changed"] == [] and s["companions"] == [] and s["rules_that_hold"] == []
    assert s["line_gain"]["verdict"] == "no" and s["line_gain"]["rule"].startswith("no board changed: by the check all 6")
    assert "rule1" not in s and "nothing is routed and no candidate row is read" in s["line_gain"]["rule"]
    rep = written(tmp_path)
    assert rep["drift"]["witnessed"] is False and rep["candidate_runs"] == [] and rep["check"]["stands"] == 6


# ---- the full mode (3 full runs: the reading when the composed way is dropped)


@pytest.mark.parametrize("bar", [False, True])
def test_full_mode_reads_every_row(tmp_path, capsys, bar):
    ready(tmp_path, capsys, full=True, bar=bar)
    rc, s, _ = run(tmp_path, capsys)
    assert rc == 0 and s["mode"] == "full" and s["line_gain"]["verdict"] == "yes" and s["rule1"]["rise"] == 0.02
    rep = written(tmp_path)
    assert rep["own_floor"]["floor"] >= 0.005 and "drift" not in rep and "rule2" in rep


def test_full_mode_guard_reads_every_row(tmp_path, capsys):
    ready(tmp_path, capsys, full=True, fresh_over={(1, "b6"): {"t1": 1}})
    rc, s, _ = run(tmp_path, capsys)
    assert rc == 0 and s["line_gain"]["verdict"] == "no" and s["line_gain"]["rule"].startswith("guard: a new T0 or T1")


# ---- stops, the hashed RULES text, written once


def _cfg(t: Path, **kw):
    cfg = json.loads((t / "cfg.json").read_text())
    cfg.update(kw)
    (t / "cfg.json").write_text(json.dumps(cfg))


def _drop_row(t: Path, run_id: str, board: str):
    p = t / "runs/eval" / run_id / S / "rows.jsonl"
    p.write_text("".join(x + "\n" for x in p.read_text().splitlines() if json.loads(x)["board"] != board))


def _edit_json(p: Path, **kw):
    p.write_text(json.dumps(dict(json.loads(p.read_text()), **kw)))


STOPS = {
    "rules not hashed": (lambda t: (t / "rules.json").unlink(), "not hashed yet"),
    "rules text edited": (lambda t: (t / "rules.md").write_text("RULES (edited after the hash)\n"), "not the text"),
    "reference rows edited": (lambda t: _drop_row(t, "ref-r2", "b6"), "not the published file"),
    "a companion row missing": (lambda t: _drop_row(t, "cand-c2", "b3"), "not exactly the 3 boards"),
    "another changed list": (lambda t: _cfg(t, changed_sha256="0" * 64), "changed_sha256"),
    "changed file edited": (lambda t: (t / "check.changed.txt").write_text("b2\n"), "changed list"),
    "a loaded wave": (lambda t: _edit_json(t / "cand-c3.record.json", waves={"1": {"loaded": True, "tree_rule_ok": True}}),
                      "a wave does not count"),
    "no tree word": (lambda t: _edit_json(t / "cand-c1.record.json", waves={"1": {"loaded": False}}), "a wave does not count"),
    "no records key": (lambda t: _cfg(t, records=None), "records maps"),
    "another commit": (lambda t: _cfg(t, candidate={"id": "cand", "commit": "bad0000", "runs": ["cand-c1", "cand-c2", "cand-c3"]}),
                       "not the candidate's (commit)"),
    "another command": (lambda t: _cfg(t, candidate={"id": "cand", "commit": COMMIT, "cmd": ["place"],
                                                     "runs": ["cand-c1", "cand-c2", "cand-c3"]}), "(command)"),
    "two fresh runs": (lambda t: _cfg(t, candidate={"id": "cand", "commit": COMMIT, "runs": ["cand-c1", "cand-c2"]}),
                       "one fresh run for each"),
    "composed way dropped": (lambda t: _edit_json(t / "check.json", composed_way="dropped: 10 changed boards"),
                             "read from full runs"),
    "another suite file": (lambda t: (t / "suite.json").write_text(json.dumps({"ids": IDS + ["b7"]})), "suite file"),
    "a companion folder missing": (lambda t: shutil.rmtree(t / "runs/eval/cand-c1" / S / "b2"), "no folder for b2"),
}


@pytest.mark.parametrize("name", sorted(STOPS))
def test_stops_print_no_number_and_write_nothing(tmp_path, capsys, name):
    ready(tmp_path, capsys)
    edit, words = STOPS[name]
    edit(tmp_path)
    rc, s, text = run(tmp_path, capsys)
    assert rc == 2 and s["written"] is False and words in s["error"], s
    assert not (tmp_path / "out/word.json").exists() and not any(token in text for token in BANNED)


def test_rules_are_hashed_once_and_before_any_row(tmp_path, capsys):
    make(tmp_path)
    shutil.rmtree(tmp_path / "runs/eval/ref-r1")       # with no hash the tool stops before it looks for a row
    rc, s, _ = run(tmp_path, capsys)
    assert rc == 2 and "not hashed yet" in s["error"]
    assert run(tmp_path, capsys, "--rules")[0] == 0
    first = (tmp_path / "rules.json").read_bytes()
    rc, s, _ = run(tmp_path, capsys, "--rules")
    assert rc == 1 and s["written"] is False and (tmp_path / "rules.json").read_bytes() == first


def test_written_once_then_check(tmp_path, capsys):
    ready(tmp_path, capsys)
    assert run(tmp_path, capsys, "--check")[0] == 1      # nothing written yet
    assert not (tmp_path / "out/word.json").exists()
    assert run(tmp_path, capsys)[0] == 0
    before = (tmp_path / "out/word.json").read_bytes()
    rc, s, _ = run(tmp_path, capsys)
    assert rc == 0 and s["check"] == "same" and s["written"] is False
    assert run(tmp_path, capsys, "--check")[0] == 0
    p = tmp_path / "runs/eval/cand-c1" / S / "rows.jsonl"
    p.write_text(p.read_text().replace("0.92", "0.5"))   # a fresh row moves after the word was written
    for extra in ((), ("--check",)):
        rc, s, _ = run(tmp_path, capsys, *extra)
        assert rc == 1 and s["check"] == "DIFFERS" and (tmp_path / "out/word.json").read_bytes() == before
