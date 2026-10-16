"""scoreboard/tools/e9_dev_gain.py on made-up rows: way (a), a lost board, way (b) by layout, a sha problem."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scoreboard" / "tools"))
import e9_dev_gain as g  # noqa: E402

BOARDS = {"s1": "small", "s2": "small", "s3": "small", "m1": "medium", "l1": "large"}
CAND = ["c-r1", "c-r2", "c-r3"]
BEST = ["b-r1", "b-r2", "b-r3"]


def row(b, clean, t2=1.0, sbs=0.1, via=3):
    return {"board": b, "status": "ok", "tiers": {"clean_pass": clean, "T0_integrity_ok": True, "T1_shorts": 0,
            "T2_legal_completion": t2, "T3_drc_errors": 0, "detail": {"required_joins": {"suite_nets": 5, "made": 5},
            "layout": {"version": {"side_by_side": sbs, "wasted_mm2": 1.0, "via_spots": via,
                                   "area_per_join_mm2": 2.0}}}}}


def setup(tmp_path, monkeypatch, runs, bad_sha=None):
    rows = {r: {b: row(b, *spec) for b, spec in v.items()} for r, v in runs.items()}
    monkeypatch.setattr(g, "ROOT", tmp_path)
    monkeypatch.setattr(g.et, "manifest", lambda suite: {"boards": [{"id": b, "band": bd} for b, bd in BOARDS.items()]})
    monkeypatch.setattr(g.sc, "load", lambda run, suite: (rows[run], "sha-" + run))
    tab = {"suite": "dev-v2-rs", "runs": [{"run": r, "rows_sha256": "sha-" + r if r != bad_sha else "x"} for r in runs]}
    (tmp_path / "t.json").write_text(json.dumps(tab))
    (tmp_path / "s.json").write_text(json.dumps({"cand": "c-r1", "rows_sha256": {"c-r1": "sha-c-r1"}, "gained": ["s3"]}))
    mb = sum(sum(spec[1] if len(spec) > 1 else 1.0 for spec in runs[r].values()) / len(BOARDS) for r in BEST) / 3
    cfg = {"table": "t.json", "out": "o", "cand": CAND, "cand_name": "c", "best": BEST, "best_name": "b",
           "best_mean_T2": round(mb, 6), "screen": "s.json", "watch": {"w": ["l1"]}}
    p = tmp_path / "cfg.json"
    p.write_text(json.dumps(cfg))
    return str(p)


def base(clean_set):
    return {b: (b in clean_set,) for b in BOARDS}


def test_way_a_yes(tmp_path, monkeypatch, capsys):
    runs = {r: base({"s1", "s2", "s3", "m1"}) for r in CAND} | {r: base({"s1", "s2"}) for r in BEST}
    assert g.main([setup(tmp_path, monkeypatch, runs)]) == 0
    rep = json.loads((tmp_path / "o.json").read_text())
    assert rep["line_gain"]["verdict"] == "yes" and rep["way_a"] and rep["gained"] == ["m1", "s3"]
    assert (tmp_path / "o.md").read_text().startswith("# line_gain")


def test_lost_in_one_run_is_no(tmp_path, monkeypatch, capsys):
    runs = {r: base({"s1", "s2", "s3", "m1"}) for r in CAND} | {r: base({"s1", "s2"}) for r in BEST}
    runs["c-r3"] = base({"s1", "s3", "m1"})
    assert g.main([setup(tmp_path, monkeypatch, runs)]) == 0
    rep = json.loads((tmp_path / "o.json").read_text())
    assert rep["line_gain"]["verdict"] == "no" and rep["lost"] == ["s2"] and "s2" in rep["cand_flips"]


def test_way_b_layout(tmp_path, monkeypatch, capsys):
    runs = {r: {b: (b in {"s1", "s2"}, 1.0, 0.2, 2) for b in BOARDS} for r in CAND}
    runs |= {r: {b: (b in {"s1", "s2"}, 1.0, 0.1, 3) for b in BOARDS} for r in BEST}
    assert g.main([setup(tmp_path, monkeypatch, runs)]) == 0
    rep = json.loads((tmp_path / "o.json").read_text())
    assert rep["line_gain"]["verdict"] == "yes" and rep["way_b"] and not rep["way_a"]
    assert sorted(rep["layout_better"]["cand"]) == ["side_by_side", "via_spots"]


def test_sha_problem_no_verdict(tmp_path, monkeypatch, capsys):
    runs = {r: base({"s1"}) for r in CAND + BEST}
    assert g.main([setup(tmp_path, monkeypatch, runs, bad_sha="c-r2")]) == 1
    assert not (tmp_path / "o.json").exists()
