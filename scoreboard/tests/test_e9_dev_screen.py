"""Made-up rows for scoreboard/tools/e9_dev_screen.py (pcb-3pzo): one CAND run against the best's 3 runs."""
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import e9_dev_screen as ds  # noqa: E402

SUITE = "dev-v2-rs"
BAND = {"s1": "small", "s2": "small", "s3": "small", "m1": "medium", "l1": "large", "l2": "large"}
BEST = ["b@r1", "b@r2", "b@r3"]


def lay(s=.1, w=1.0, vs=2.0, a=3.0):
    return {"side_by_side": s, "wasted_mm2": w, "via_spots": vs, "area_per_join_mm2": a}


def row(board, clean, t2=1.0, t0=True, t1=0, v=None):
    return {"board": board, "status": "ok",
            "tiers": {"clean_pass": clean, "T2_legal_completion": t2, "T0_integrity_ok": t0, "T1_shorts": t1,
                      "detail": {"layout": {"version": v or lay()}}}}


def base():
    return {"s1": row("s1", True), "s2": row("s2", False, .9), "s3": row("s3", False, .9), "m1": row("m1", True),
            "l1": row("l1", False, .8), "l2": row("l2", True)}


def screen(tmp_path, monkeypatch, cand, best=None, bad_sha=False):
    best = best or [base(), base(), base()]
    monkeypatch.setattr(ds, "ROOT", tmp_path)
    monkeypatch.setattr(ds.et, "manifest", lambda suite: {"boards": [{"id": b, "band": x} for b, x in BAND.items()]})
    shas, means = [], []
    for run, rows in zip(["c@r1"] + BEST, [cand] + best):
        d = tmp_path / "runs/eval" / run / SUITE
        d.mkdir(parents=True)
        raw = "".join(json.dumps(r) + "\n" for r in rows.values()).encode()
        (d / "results.jsonl").write_bytes(raw)
        shas.append({"run": run, "rows_sha256": "0" * 64 if bad_sha else hashlib.sha256(raw).hexdigest()})
        means.append(sum(r["tiers"]["T2_legal_completion"] for r in rows.values()) / len(rows))
    (tmp_path / "t.json").write_text(json.dumps({"suite": SUITE, "runs": shas}))
    cfg = {"table": "t.json", "out": "out", "cand": "c@r1", "cand_name": "c", "best": BEST, "best_name": "b",
           "best_mean_T2": round(sum(means[1:]) / 3, 6), "watch": {"w": ["l1"]}}
    (tmp_path / "cfg.json").write_text(json.dumps(cfg))
    rc = ds.main([str(tmp_path / "cfg.json")])
    return rc, (json.loads((tmp_path / "out.json").read_text()) if rc == 0 else None)


def test_two_more_clean_pass(tmp_path, monkeypatch):
    cand = base()
    cand["s2"], cand["s3"] = row("s2", True), row("s3", True)
    rc, rep = screen(tmp_path, monkeypatch, cand)
    assert rc == 0 and rep["word"]["word"] == "SCREEN PASS" and rep["gained"] == ["s2", "s3"]
    assert rep["line_gain"]["verdict"] == "pending" and (tmp_path / "out.md").is_file()


def test_board_clean_in_two_of_three_best_runs_is_not_in_the_bar(tmp_path, monkeypatch):
    best = [base(), base(), base()]
    best[0]["s2"] = row("s2", True)
    best[1]["s2"] = row("s2", True)
    cand = base()
    cand["s2"], cand["s3"] = row("s2", True), row("s3", True)
    rc, rep = screen(tmp_path, monkeypatch, cand, best)
    assert rep["clean"]["best_every_run"] == 3 and rep["gained"] == ["s2", "s3"] and "s2" in rep["flips"]


def test_one_more_small_fails_one_more_large_passes(tmp_path, monkeypatch):
    cand = base()
    cand["s2"] = row("s2", True)
    assert screen(tmp_path / "a", monkeypatch, cand)[1]["word"]["word"] == "SCREEN FAIL"
    cand = base()
    cand["l1"] = row("l1", True)
    rep = screen(tmp_path / "b", monkeypatch, cand)[1]
    assert rep["word"]["word"] == "SCREEN PASS" and rep["word"]["large_change"] == 1
    assert rep["watch"]["w"]["l1"]["cand"]["clean"] is True


def test_lost_board_fails_even_with_gains(tmp_path, monkeypatch):
    cand = base()
    cand["s2"], cand["s3"], cand["l1"] = row("s2", True), row("s3", True), row("l1", True)
    cand["s1"] = row("s1", False, .99)
    rep = screen(tmp_path, monkeypatch, cand)[1]
    assert rep["lost"] == ["s1"] and rep["word"]["word"] == "SCREEN FAIL" and rep["line_gain"]["verdict"] == "no"


def test_t0t1_added_unless_every_best_run_fails(tmp_path, monkeypatch):
    cand = base()
    cand["s2"], cand["s3"] = row("s2", True), row("s3", True)
    cand["l1"] = row("l1", False, .8, t1=2)
    rep = screen(tmp_path / "a", monkeypatch, cand)[1]
    assert rep["added_T0_T1"] == ["l1"] and rep["word"]["word"] == "SCREEN FAIL"
    best = [base(), base(), base()]
    for b in best:
        b["l1"] = row("l1", False, .8, t1=1)
    rep = screen(tmp_path / "b", monkeypatch, cand, best)[1]
    assert rep["added_T0_T1"] == [] and rep["word"]["word"] == "SCREEN PASS"


def test_layout_way_uses_mean_of_three_best_runs(tmp_path, monkeypatch):
    best = [base(), base(), base()]
    for b, w in zip(best, (1.0, 1.0, 4.0)):  # best's wasted on s1 = mean 2.0
        b["s1"] = row("s1", True, v=lay(w=w))
    cand = base()
    cand["s1"] = row("s1", True, v=lay(w=1.5, a=2.0))
    rep = screen(tmp_path, monkeypatch, cand, best)[1]
    assert rep["layout"]["wasted_mm2"]["best"] == round((2.0 + 1.0 + 1.0) / 3, 6)
    assert rep["word"]["way_b"] and rep["word"]["word"] == "SCREEN PASS"


def test_sha_mismatch_is_a_problem(tmp_path, monkeypatch):
    rc, rep = screen(tmp_path, monkeypatch, base(), bad_sha=True)
    assert rc == 1 and rep is None
