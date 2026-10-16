"""Made-up rows for scoreboard/tools/e9_screen.py (pcb-u99l): each way to pass and each guard."""
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import e9_screen as sc  # noqa: E402

BAND = {"s1": "small", "s2": "small", "s3": "small", "m1": "medium", "l1": "large", "l2": "large"}


def lay(s=.1, w=1.0, vs=2.0, a=3.0):
    return {"side_by_side": s, "wasted_mm2": w, "via_spots": vs, "area_per_join_mm2": a}


def row(board, clean, t2=1.0, t0=True, t1=0, v=None, p0=True):
    return {"board": board, "P0_ok": p0,
            "tiers": {"clean_pass": clean, "T2_legal_completion": t2, "T0_integrity_ok": t0, "T1_shorts": t1,
                      "detail": {"layout": {"version": v or lay(), "designer": lay()}}}}


def base():
    return [row("s1", True), row("s2", False, .9), row("s3", False, .9), row("m1", True), row("l1", False, .8),
            row("l2", True)]


def run(best, cand):
    c = sc.compare(best, cand, BAND)
    return c, sc.word(c)


def test_two_more_clean_pass():
    cand = base()
    cand[1], cand[2] = row("s2", True), row("s3", True)
    c, w = run(base(), cand)
    assert w["word"] == "SCREEN PASS" and w["rule"].startswith("a") and c["gained"] == ["s2", "s3"]


def test_one_more_small_fails_one_more_large_passes():
    cand = base()
    cand[1] = row("s2", True)
    assert run(base(), cand)[1]["word"] == "SCREEN FAIL"
    cand = base()
    cand[4] = row("l1", True)
    c, w = run(base(), cand)
    assert w["word"] == "SCREEN PASS" and w["large_change"] == 1


def test_lost_board_fails_even_with_gains():
    cand = base()
    cand[1], cand[2], cand[4] = row("s2", True), row("s3", True), row("l1", True)
    cand[0] = row("s1", False, .99)
    c, w = run(base(), cand)
    assert c["lost"] == ["s1"] and w["word"] == "SCREEN FAIL" and "lost" in w["rule"]


def test_t0t1_added_fails():
    cand = base()
    cand[1], cand[2] = row("s2", True), row("s3", True)
    cand[4] = row("l1", False, .8, t1=2)
    c, w = run(base(), cand)
    assert c["t0t1_added"] == ["l1"] and w["word"] == "SCREEN FAIL"
    cand[4] = row("l1", False, .8, t0=False)
    assert run(base(), cand)[1]["word"] == "SCREEN FAIL"


def test_t2_floor():
    cand = base()
    cand[1], cand[2] = row("s2", True), row("s3", True)
    cand[4] = row("l1", False, .8 - 6 * .0051)  # mean falls by .0051 more than the gains add
    c, _ = run(base(), cand)
    # gains add (.1+.1)/6 = .0333; the l1 drop takes .0306/6 = .0051: change stays positive -> pass
    assert c["mean_T2"]["change"] > 0
    cand = base()
    cand[4] = row("l1", True)
    cand[1] = row("s2", False, .9 - 6 * .0218)  # large +1 adds .2/6 = .0333; s2 takes .0218: change +.0115
    assert run(base(), cand)[1]["word"] == "SCREEN PASS"
    cand[2] = row("s3", False, .9 - 6 * .0170)  # total change +.0333 -.0218 -.0170 = -.0055 < -.005
    c, w = run(base(), cand)
    assert c["mean_T2"]["change"] < -0.005 and w["word"] == "SCREEN FAIL" and "mean T2" in w["rule"]


def test_layout_way():
    better = lay(s=.2, w=.5, vs=2.0, a=3.0)  # better on side_by_side and wasted, equal on the rest
    cand = [row(r["board"], r["tiers"]["clean_pass"], r["tiers"]["T2_legal_completion"],
                v=better if r["tiers"]["clean_pass"] else None) for r in base()]
    c, w = run(base(), cand)
    assert w["word"] == "SCREEN PASS" and w["rule"].startswith("b") and w["layout_better"]["cand"] == [
        "side_by_side", "wasted_mm2"]
    mixed = lay(s=.2, w=.5, vs=3.0, a=3.0)  # worse on via_spots
    cand = [row(r["board"], r["tiers"]["clean_pass"], r["tiers"]["T2_legal_completion"],
                v=mixed if r["tiers"]["clean_pass"] else None) for r in base()]
    assert run(base(), cand)[1]["word"] == "SCREEN FAIL"


def test_layout_way_with_a_swap_needs_no_lost():
    better = lay(s=.2, w=.5)
    cand = [row(r["board"], r["tiers"]["clean_pass"], r["tiers"]["T2_legal_completion"], v=better)
            for r in base()]
    cand[0], cand[1] = row("s1", False, .9, v=better), row("s2", True, 1.0, v=better)  # swap, equal totals
    c, w = run(base(), cand)
    assert w["word"] == "SCREEN FAIL" and w["way_b"] and w["way_b_without_lost_guard"]


def test_identical_runs_fail():
    c, w = run(base(), base())
    assert w["word"] == "SCREEN FAIL" and c["mean_T2"]["change"] == 0


def test_p0_fail_is_not_clean():
    cand = base()
    cand[1], cand[2] = row("s2", True, p0=False), row("s3", True, p0=False)
    assert run(base(), cand)[1]["word"] == "SCREEN FAIL"


def test_board_sets_must_match():
    assert sc.compare(base(), base()[:-1], BAND).get("problems")


def test_main_rehashes_rows(tmp_path, monkeypatch):
    monkeypatch.setattr(sc, "ROOT", tmp_path)
    runs = []
    for name, rows in (("B", base()), ("C", base())):
        d = tmp_path / name / "suite"
        d.mkdir(parents=True)
        raw = "\n".join(json.dumps(r) for r in rows).encode()
        (d / "rows.jsonl").write_bytes(raw)
        runs.append({"run": name, "dir": f"{name}/suite", "tree": "x",
                     "rows_sha256": hashlib.sha256(raw).hexdigest(), "table": {"clean": 3}})
    man = {"boards": [{"id": k, "band": v} for k, v in BAND.items()]}
    monkeypatch.setattr(sc.et, "manifest", lambda suite: man)
    t = tmp_path / "t.json"
    t.write_text(json.dumps({"suite": "s", "runs": runs}))
    assert sc.main([str(t), str(tmp_path / "out"), "B", "C"]) == 0
    assert json.loads((tmp_path / "out.json").read_text())["word"]["word"] == "SCREEN FAIL"
    runs[1]["rows_sha256"] = "0" * 64
    t.write_text(json.dumps({"suite": "s", "runs": runs}))
    assert sc.main([str(t), str(tmp_path / "out2"), "B", "C"]) == 1
