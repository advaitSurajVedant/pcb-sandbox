"""decide_place_suite_g1.py (pcb-r7bm step 1) on made-up rows and made-up trees. No stored row of the repository is
read: the only thing taken from it is g1's comparison (eval/compare.py at 4507179, from git by blob id)."""
from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import types
from pathlib import Path

import pytest

_spec = importlib.util.spec_from_file_location(
    "decide_place_suite_g1_under_test", Path(__file__).resolve().parents[1] / "tools/decide_place_suite_g1.py")
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)

CMP, SRC = M.g1_load()
BOARDS = [f"b{i}" for i in range(8)]
META = {"candidate": "x", "evaluator": "e7", "suite": "s", "suite_sha256": "h", "budget": 1, "hardware": 2,
        "kicad_version": "9"}
C1, C2, C3, C4, C5 = M.COND
PIN = {"name": "pin", "commit": "abc1234", "eval_commit": "e", "budget_s": 300.0, "seed": 0}
CAND = {"id": "cand-v1", "version": "v1", "commit": "c0ffee1", "source": "placer"}


def tiers(t2=1.0, clean=True, t0=True, t1=0, t3=0, flags=()):
    return {"T0_integrity_ok": t0, "T1_shorts": t1, "T2_legal_completion": t2, "T3_drc_errors": t3,
            "T4_constraint_violations": None, "T5_wl_ratio": 1.0, "T5_vias": 0, "T5_runtime_s": 1.0,
            "clean_pass": clean, "flags": list(flags)}


GOOD, POOR, FULL = tiers(), tiers(t2=0.5, clean=False, t3=2), tiers(clean=False, t3=2)
DIRTY, VOID = tiers(clean=False, t3=1), tiers(t2=0.0, clean=False, t0=False, t1=None, t3=None, flags=("P0",))


def base_b():   # the champion: b0 and b1 clean in every row, the rest half routed
    return {b: (GOOD if b in ("b0", "b1") else POOR) for b in BOARDS}


def base_a():   # a candidate that completes b2..b6 cleanly and leaves b7 as the champion has it
    return {b: (POOR if b == "b7" else GOOD) for b in BOARDS}


def side(spec):
    out = []
    for b in BOARDS:
        per = spec[b] if isinstance(spec[b], list) else [spec[b]] * 3
        out += [{"board": b, "tiers": dict(t)} for t in per]
    return out


def read(a, b, role="dev", meta_a=None):
    return M.reading(CMP, side(a), side(b), meta_a or dict(META), dict(META, candidate="champion"), role)


def failed(rd):
    return [k for k, ok in rd["conditions"].items() if not ok]


def test_the_comparison_is_g1s_by_blob_id_and_never_the_trees_module():
    at = subprocess.run(["git", "rev-parse", f"{M.G1['commit']}:{M.G1['path']}"], cwd=M.ROOT, capture_output=True,
                        text=True).stdout.strip()
    assert at == M.G1["blob"] == SRC["blob"]
    assert CMP.GATE == "g1" and CMP.__name__ == M.NAME != "eval.compare"
    assert "clean_left_out" in CMP.decide(side(base_b()), side(base_b()), META, META, "dev")


def test_a_wrong_blob_id_stops():
    with pytest.raises(M.Stop, match="blob id"):
        M.g1_load(blob="0" * 40)


@pytest.mark.parametrize("mod", [types.SimpleNamespace(GATE="e7"), types.SimpleNamespace()])
def test_another_gate_stops(mod):
    with pytest.raises(M.Stop, match="GATE"):
        M.gate_check(mod)


def test_all_five_hold_promote_on_dev_inconclusive_as_guard():
    rd = read(base_a(), base_b())
    assert failed(rd) == [] and rd["word"] == "PROMOTE" and rd["gate"] == "g1"
    assert read(base_a(), base_b(), "guard")["word"] == "INCONCLUSIVE"
    assert rd["words_by_role"]["guard"]["word"] == "INCONCLUSIVE"


def test_condition_1_fails_alone():
    a = base_a()
    a["b7"] = [POOR, dict(POOR, T1_shorts=1), POOR]
    rd = read(a, base_b())
    assert failed(rd) == [C1] and (rd["word"], rd["reason"]) == ("REJECT", M.COND1_ALONE)
    assert rd["numbers"]["1"]["A_boards_with_T0_false_or_T1_not_0"] == ["b7"]
    assert rd["words_by_role"]["guard"]["word"] == "REJECT"


def test_condition_2_fails_alone():
    b = {k: (GOOD if k in ("b0", "b1") else POOR if k == "b7" else FULL) for k in BOARDS}
    a = dict(base_a(), b7=tiers(t2=0.0, clean=False, t3=2))   # b2..b6 newly clean, b7 loses its half
    rd = read(a, b)
    assert failed(rd) == [C2] and (rd["word"], rd["reason"]) == ("INCONCLUSIVE", f"failed {C2}")
    assert rd["numbers"]["2"]["T2_lower_bound"] < -CMP.GATE_EPS <= rd["numbers"]["2"]["clean_steady_lower_bound"]


def test_condition_3_fails_alone_on_a_equals_b():
    rd = read(base_b(), base_b())
    assert failed(rd) == [C3] and (rd["word"], rd["reason"]) == ("INCONCLUSIVE", f"failed {C3}")
    ck = M.control_check(rd)
    assert ck["ok"] and ck["expected_word"] == "INCONCLUSIVE" and ck["through_condition_1_alone"] is None


def test_condition_4_fails_alone():
    a = base_a()
    a["b0"] = [GOOD, GOOD, DIRTY]
    rd = read(a, base_b())
    assert failed(rd) == [C4] and (rd["word"], rd["reason"]) == ("REJECT", f"failed {C4}")
    assert rd["numbers"]["4"]["of_them_not_clean_for_A"] == ["b0"]
    assert rd["numbers"]["4"]["B_clean_on_every_seed"] == ["b0", "b1"]


def test_condition_5_fails_alone():
    rd = read(base_a(), base_b(), meta_a=dict(META, hardware=3))
    assert failed(rd) == [C5] and rd["word"] == "INCONCLUSIVE" and rd["reason"].startswith("not comparable")
    assert rd["numbers"]["5"]["mismatch"] == ["hardware"]


def test_a_board_that_flips_in_b_is_left_out_of_the_clean_half_only():
    b = dict(base_b(), b1=[GOOD, GOOD, DIRTY])
    a = {k: (GOOD if k == "b0" else DIRTY if k == "b1" else POOR if k == "b7" else FULL) for k in BOARDS}
    rd = read(a, b)   # T2 rises on b2..b6; the only clean difference is on the flipping board b1
    n2, n3 = rd["numbers"]["2"], rd["numbers"]["3"]
    assert rd["clean_left_out"] == n2["clean_left_out"] == ["b1"] and failed(rd) == []
    assert n2["clean_steady_lower_bound"] == 0 and n2["clean_steady_boards"] == 7
    assert n2["clean_all_boards_lower_bound_not_read_by_g1"] < -CMP.GATE_EPS   # e7's half would have failed
    assert (n3["T2"]["n"], n3["T3"]["n"], n3["clean_pass"]["n"]) == (8, 8, 8)
    assert rd["numbers"]["4"]["B_clean_on_every_seed"] == ["b0"]
    a["b1"] = [DIRTY, dict(DIRTY, T1_shorts=2), DIRTY]   # the board still counts everywhere else
    assert failed(read(a, b)) == [C1]


def test_every_board_of_b_flipping_fails_the_clean_half_and_the_control():
    b = {k: [GOOD, POOR, POOR] for k in BOARDS}
    rd = read(b, b)
    assert rd["clean_left_out"] == BOARDS and not rd["conditions"][C2]
    assert rd["numbers"]["2"]["clean_steady_boards"] == 0 and rd["numbers"]["2"]["clean_steady_lower_bound"] is None
    ck = M.control_check(rd)
    assert not ck["ok"] and f"condition {C2} fails on A = B" in ck["why_not"]


def test_a_equals_b_with_one_t0_failure_rejects_through_condition_1_alone():
    b = dict(base_b(), b7=[VOID, POOR, POOR])
    rd = read(b, b)
    assert failed(rd) == [C1, C3] and (rd["word"], rd["reason"]) == ("REJECT", M.COND1_ALONE)
    ck = M.control_check(rd)
    assert ck["ok"] and ck["expected_word"] == "REJECT" and ck["through_condition_1_alone"] is True
    assert all(w == {"word": "REJECT", "reason": M.COND1_ALONE} for w in rd["words_by_role"].values())


def test_the_control_check_fails_on_a_reading_that_is_not_a_equals_b():
    ck = M.control_check(read(base_a(), base_b()))
    assert not ck["ok"] and any("3_improves holds" in w for w in ck["why_not"])
    assert any("not 0" in w for w in ck["why_not"]) and any("PROMOTE" in w for w in ck["why_not"])


# ---- made-up trees ----

def put_run(root, suite, run, spec, ssha, source="grid", commit=None, boards=BOARDS):
    d = root / "runs/eval" / run / suite
    d.mkdir(parents=True, exist_ok=True)
    lines = []
    for b in boards:
        t = dict(spec[b], evaluator="e7", detail={"kicad_version": "9.0"})
        lines.append(json.dumps({"board": b, "P0_ok": "P0" not in t["flags"], "scorer": "p1", "evaluator": "e7",
                                 "inner_router": PIN, "tiers": t}))
    (d / "rows.jsonl").write_text("\n".join(lines) + "\n")
    (d / "meta.json").write_text(json.dumps({"cpus": [0, 1], "jobs": 1, "key": {
        "suite": suite, "manifest_sha256": ssha, "scorer": "p1", "source": source, "commit": commit,
        "placer_cap_s": 300.0, "inner_router": PIN}}))
    return M.sha((d / "rows.jsonl").read_bytes())


def tree(root, grid_specs=None, suite="place-x"):
    (root / "eval/suites").mkdir(parents=True)
    sf = root / f"eval/suites/{suite}.json"
    sf.write_text(json.dumps({"ids": BOARDS}))
    ssha = M.sha(sf.read_bytes())
    specs = grid_specs or [base_b()] * 3
    runs = [{"id": f"grid-{i}", "rows_sha256": put_run(root, suite, f"grid-{i}", s, ssha)} for i, s in enumerate(specs, 1)]
    (root / "bar.json").write_text(json.dumps({"suite": suite, "suite_sha256": ssha, "release": "e7",
                                               "evaluator": "e7", "scorer": "p1", "runs": runs}))
    return ssha


def cfg(root, name, mode="control", role="dev", suite="place-x", **more):
    c = {"task": "t", "date": "2026-01-01", "mode": mode, "suite": suite, "role": role, "bar": "bar.json",
         "pin": PIN["commit"], "stem": f"rep/{name}", "rules_file": f"rep/{name}.rules.json", "knew": ["nothing"], **more}
    p = root / f"{name}.cfg.json"
    p.write_text(json.dumps(c))
    return str(p)


def call(capsys, root, step, cfg_path, *more):
    rc = M.main([step, "--cfg", cfg_path, "--root", str(root), *more])
    return rc, json.loads(capsys.readouterr().out.strip().splitlines()[-1])


def both(capsys, root, cfg_path):
    rc, line = call(capsys, root, "rules", cfg_path)
    assert rc == 0 and line["rows_opened"] == 0
    return call(capsys, root, "run", cfg_path)


def test_control_end_to_end_reject_through_condition_1_written_once(tmp_path, capsys):
    tree(tmp_path, [dict(base_b(), b7=VOID), base_b(), base_b()])
    k = cfg(tmp_path, "control")
    rc, line = both(capsys, tmp_path, k)
    assert rc == 0 and (line["word"], line["reason"], line["control_ok"]) == ("REJECT", M.COND1_ALONE, True)
    rep = json.loads((tmp_path / "rep/control.json").read_text())
    assert rep["candidate"] is None and rep["can_promote"] is False and rep["comparison"]["blob"] == M.G1["blob"]
    assert rep["conditions"] == {C1: False, C2: True, C3: False, C4: True, C5: True}
    d = rep["condition_1_boards"]
    assert [x["board"] for x in d] == ["b7"] and (d[0]["P0_fails_in"], d[0]["T0_fails_in"], d[0]["rows"]) == (1, 1, 3)
    md = (tmp_path / "rep/control.md").read_text()
    assert "PASSED" in md and "**REJECT**" in md and md.startswith(M.rules_text(json.loads(Path(k).read_text())))
    assert call(capsys, tmp_path, "run", k)[0] == 2                      # written once
    rc, line = call(capsys, tmp_path, "run", k, "--check")
    assert rc == 0 and line["same_as_stored"] is True
    assert call(capsys, tmp_path, "rules", k)[0] == 2                    # fixed once


def test_rules_step_opens_no_row_and_the_run_stops_without_rows(tmp_path, capsys):
    tree(tmp_path)
    shutil.rmtree(tmp_path / "runs")
    k = cfg(tmp_path, "control")
    rc, line = call(capsys, tmp_path, "rules", k)
    assert rc == 0 and line["rows_opened"] == 0 and not (tmp_path / "rep/control.json").exists()
    rc, line = call(capsys, tmp_path, "run", k)
    assert rc == 2 and "no rows file" in line["STOP"]


@pytest.mark.parametrize("what", ["cfg", "head", "no_rules"])
def test_run_stops_when_cfg_or_head_changed_after_the_rules_step(tmp_path, capsys, what):
    tree(tmp_path)
    k = cfg(tmp_path, "control")
    assert call(capsys, tmp_path, "rules", k)[0] == 0
    if what == "cfg":
        cfg(tmp_path, "control", knew=["nothing", "and something more"])
    elif what == "head":
        md = tmp_path / "rep/control.md"
        md.write_text(md.read_text().replace("R4 P0 FIRST", "R4 P0 LAST"))
    else:
        (tmp_path / "rep/control.rules.json").unlink()
    rc, line = call(capsys, tmp_path, "run", k)
    assert rc == 2 and not (tmp_path / "rep/control.json").exists()
    assert {"cfg": "cfg file", "head": "head", "no_rules": "rules step"}[what] in line["STOP"]


def test_a_changed_tool_after_the_rules_step_stops(tmp_path, capsys):
    tree(tmp_path)
    k = cfg(tmp_path, "control")
    assert call(capsys, tmp_path, "rules", k)[0] == 0
    c, s = M.cfg_load(k)
    head = M.head_of((tmp_path / "rep/control.md").read_text())
    assert M.rules_fixed(c, s, head, tmp_path)["tool_sha256"] == M.tool_sha()
    with pytest.raises(M.Stop, match="this tool"):
        M.rules_fixed(c, s, head, tmp_path, tool="0" * 64)


def test_a_bar_rows_file_that_is_not_the_published_one_stops(tmp_path, capsys):
    ssha = tree(tmp_path)
    put_run(tmp_path, "place-x", "grid-2", dict(base_b(), b5=FULL), ssha)
    rc, line = both(capsys, tmp_path, cfg(tmp_path, "control"))
    assert rc == 2 and "not the published file" in line["STOP"]


def test_a_void_row_decide_would_not_read_as_void_stops(tmp_path, capsys):
    tree(tmp_path, [dict(base_b(), b7=dict(VOID, T2_legal_completion=0.4)), base_b(), base_b()])
    rc, line = both(capsys, tmp_path, cfg(tmp_path, "control"))
    assert rc == 2 and "void" in line["STOP"]


def test_a_control_that_fails_exits_3_and_blocks_the_candidate(tmp_path, capsys):
    ssha = tree(tmp_path, [{b: GOOD for b in BOARDS}, {b: POOR for b in BOARDS}, {b: POOR for b in BOARDS}])
    rc, line = both(capsys, tmp_path, cfg(tmp_path, "control"))
    assert rc == 3 and line["control_ok"] is False and line["clean_left_out"] == 8
    assert "**FAILED**" in (tmp_path / "rep/control.md").read_text()
    assert call(capsys, tmp_path, "run", cfg(tmp_path, "control"), "--check")[0] == 3
    put_run(tmp_path, "place-x", "c1", base_a(), ssha, "placer", "c0ffee1234")
    k = cfg(tmp_path, "cand", "candidate", control="rep/control",
            candidate=dict(CAND, runs=["c1"], counts_by="run_reports", run_reports=["r1.json"]))
    rc, line = both(capsys, tmp_path, k)
    assert rc == 2 and "does not show" in line["STOP"] and not (tmp_path / "rep/cand.json").exists()


def test_cfg_stops(tmp_path, capsys):
    tree(tmp_path)
    cand = dict(CAND, runs=["c1", "c2"], counts_by="run_reports", run_reports=["r1.json", "r2.json"])
    for kw, word in (({"mode": "candidate", "candidate": cand}, "must name the suite's control"),
                     ({"mode": "control", "candidate": cand}, "names no candidate"),
                     ({"mode": "candidate", "role": "guard", "candidate": dict(cand, partial_runs=["c1"])}, "first run"),
                     ({"mode": "candidate", "role": "guard", "candidate": dict(cand, run_reports=["r1.json"])}, "one run report"),
                     ({"mode": "control", "bar": "../bar.json"}, "'..'"),
                     ({"mode": "control", "role": "smoke"}, "role one of")):
        rc, line = call(capsys, tmp_path, "rules", cfg(tmp_path, "x", **kw))
        assert rc == 2 and word in line["STOP"], kw


def test_candidate_end_to_end_after_a_passed_control(tmp_path, capsys, monkeypatch):
    ssha = tree(tmp_path)
    assert both(capsys, tmp_path, cfg(tmp_path, "control"))[1]["word"] == "INCONCLUSIVE"
    seen = []
    monkeypatch.setattr(M.S, "runs_of", lambda who, *a: seen.append((who["id"], a[0], a[2])) or ([], [{"run": "c1"}], {}, None))
    short = dict(base_a(), b7=dict(POOR, T1_shorts=1))
    for run, spec in (("c1", base_a()), ("c2", base_a()), ("c3", base_a()), ("s1", short), ("s2", short), ("o1", base_a())):
        put_run(tmp_path, "place-x", run, spec, ssha, "grid" if run == "o1" else "placer", "c0ffee1234")

    def cand(name, runs, **kw):
        return cfg(tmp_path, name, "candidate", control="rep/control", candidate=dict(
            CAND, runs=runs, counts_by="run_reports", run_reports=[f"{r}.json" for r in runs]), **kw)
    rc, line = both(capsys, tmp_path, cand("good", ["c1", "c2", "c3"]))
    rep = json.loads((tmp_path / "rep/good.json").read_text())
    assert rc == 0 and line["word"] == rep["word"] == "PROMOTE" and rep["can_promote"] is True
    assert seen == [("cand-v1", "place-x", PIN["commit"])] and rep["control_named"]["ok"] is True
    assert rep["first_run_alone"]["word"] == "PROMOTE" and rep["first_run_alone_differs"] is False
    assert rep["reading"]["seeds_of_A_per_board"] == [3] and rep["candidate"]["rows"] == 24
    rc, line = both(capsys, tmp_path, cand("guard", ["c1", "c2", "c3"], role="guard"))
    assert rc == 0 and line["word"] == "INCONCLUSIVE"
    assert json.loads((tmp_path / "rep/guard.json").read_text())["can_promote"] is False
    rc, line = both(capsys, tmp_path, cand("short", ["s1", "s2"]))   # F8: reject, every other condition given
    rep = json.loads((tmp_path / "rep/short.json").read_text())
    assert rc == 0 and (rep["word"], rep["reason"]) == ("REJECT", M.COND1_ALONE)
    assert rep["conditions"] == {C1: False, C2: True, C3: True, C4: True, C5: True}
    d = rep["condition_1_boards"]
    assert [x["board"] for x in d] == ["b7"] and (d[0]["T1_above_0_in"], d[0]["rows"], d[0]["T0_fails_in"]) == (2, 2, 0)
    assert "b7: P0 fails in 0, T0 fails in 0, T1 above 0 in 2 of 2 rows" in (tmp_path / "rep/short.md").read_text()
    rc, line = both(capsys, tmp_path, cand("other", ["o1"]))
    assert rc == 2 and "not a run of cand-v1" in line["STOP"]


def test_composed_record_path_with_a_partial_run(tmp_path, capsys):
    ssha = tree(tmp_path, suite="place-v1")
    s1 = put_run(tmp_path, "place-v1", "c1", base_a(), ssha, "placer", "c0ffee1234")
    s2 = put_run(tmp_path, "place-v1", "c1-rr", base_a(), ssha, "placer", "c0ffee1234", boards=["b2", "b3"])
    rec = tmp_path / M.D.tool("place_e7").RECORD
    rec.parent.mkdir(parents=True)
    rec.write_text(json.dumps({"runs": [{"id": "c1", "rows_sha256": s1}, {"id": "c1-rr", "rows_sha256": s2}]}))
    cand = dict(CAND, runs=["c1", "c1-rr"], counts_by="composed_record")
    rc, line = both(capsys, tmp_path, cfg(tmp_path, "whole", "candidate", "guard", "place-v1", candidate=cand))
    assert rc == 2 and "are not the suite's" in line["STOP"]          # the re-run is not named as partial
    k = cfg(tmp_path, "part", "candidate", "guard", "place-v1", candidate=dict(cand, partial_runs=["c1-rr"]))
    rc, line = both(capsys, tmp_path, k)
    rep = json.loads((tmp_path / "rep/part.json").read_text())
    assert rc == 0 and line["word"] == "INCONCLUSIVE" and rep["reading"]["seeds_of_A_per_board"] == [1, 2]
    assert rep["words_by_role"]["dev"]["word"] == "PROMOTE" and rep["control_named"] is None
    rec.write_text(json.dumps({"runs": [{"id": "c1", "rows_sha256": s1}, {"id": "c1-rr", "rows_sha256": "0" * 64}]}))
    rc, line = call(capsys, tmp_path, "run", k, "--check")
    assert rc == 2 and "composed file" in line["STOP"]
    k2 = cfg(tmp_path, "wrong", "candidate", "guard", "place-v1", candidate=dict(cand, runs=["c1"]), bar="bar.json")
    tree2 = tmp_path / "t2"
    tree2.mkdir()
    tree(tree2)                                                         # another suite: no composed record for it
    k3 = cfg(tree2, "x", "candidate", "guard", candidate=dict(cand, runs=["c1"]))
    put_run(tree2, "place-x", "c1", base_a(), M.sha((tree2 / "eval/suites/place-x.json").read_bytes()), "placer", "c0ffee1234")
    rc, line = both(capsys, tree2, k3)
    assert rc == 2 and "composed record is place-v1's" in line["STOP"] and k2
