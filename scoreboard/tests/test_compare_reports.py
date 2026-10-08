"""scoreboard/tools/compare_reports.py: per-board report compare, rule A and the track-width scan (pcb-zwy)."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scoreboard/tools"))
import compare_reports as cr  # noqa: E402

REPORTS = ROOT / "scoreboard/reports"
V17, V16 = REPORTS / "2026-10-08-dev-v1-fr-keepout-v17-e3.json", REPORTS / "2026-10-08-dev-v1-fr-keepout-v16-e3.json"


def row(board, t2, t3=0, rt=10.0, clean=None, unc=0, seed=0):
    clean = t2 == 1.0 and t3 == 0 if clean is None else clean
    return {"board": board, "seed": seed, "status": "ok", "runtime_s": rt,
            "tiers": {"T0_integrity_ok": True, "T1_shorts": 0, "T2_legal_completion": t2, "T3_drc_errors": t3,
                      "T4_constraint_violations": None, "T5_wl_ratio": 1.0, "T5_vias": 4, "T5_runtime_s": rt,
                      "clean_pass": clean, "flags": []},
            "detail": {"required": 10, "unconnected_legal": unc, "error_types": {"clearance": t3} if t3 else {},
                       "deleted_copper": 0},
            "candidate_info": {"reroute": {"before": unc + 1, "after": unc, "skipped": None}}}


def report(rows, rc_="abc1234"):
    return {"id": "cand", "evaluator": "e3", "status": "e3", "router_commit": rc_, "suite": "dev",
            "suite_version": "dev-v1", "suite_sha256": "s", "budget": {}, "kicad_version": "9.0.8",
            "decision": "inconclusive", "boards": rows, "aggregate": {"mean_T2": 0.0}}


def test_tolerance_regression_and_rule_a():
    new = report([row("video-x", 0.60), row("b1", 0.985), row("b2", 1.0), row("b3", 1.0, rt=50.0)])
    old = report([row("video-x", 0.62), row("b1", 1.0), row("b2", 0.9), row("b3", 1.0, rt=10.0)])
    res = cr.compare_reports(new, old)
    rows = {r["board"]: r for r in res["rows"]}
    assert rows["video-x"]["tol"] == 0.03 and not rows["video-x"]["regressed"]  # -0.02 within 0.03
    assert rows["b1"]["tol"] == 0.01 and rows["b1"]["regressed"]  # -0.015 beyond 0.01
    assert res["regressed"] == ["b1"]
    assert res["wlt"] == [1, 0, 3]  # b2 wins T2; video-x, b1 lose T2; b3 loses runtime
    assert res["per_tier"]["T2"] == {"win": 1, "loss": 2}
    assert res["rule_a"] == {"t0_t3_wins": 1, "t0_t3_losses": 2, "holds": False}
    assert set(res["changed"]) == {"video-x", "b1", "b2"}
    lines = cr.summary_lines(res, None)
    assert lines[3].startswith("REGRESSED b1")


def test_line_cap():
    new = report([row(f"b{i}", 1.0) for i in range(60)])
    old = report([row(f"b{i}", 0.5) for i in range(60)])
    lines = cr.summary_lines(cr.compare_reports(new, old), None)
    assert len(lines) == cr.MAX_LINES - 1 and lines[-1].startswith("... ")


SEG = '\t(segment\n\t\t(start {x} 1)\n\t\t(end {x} 5)\n\t\t(width {w})\n\t\t(layer "F.Cu")\n\t\t(net 1)\n\t)\n'


def board(*segs):
    return "(kicad_pcb\n" + "".join(SEG.format(x=x, w=w) for x, w in segs) + ")\n"


def test_width_scan_new_copper_only(tmp_path):
    inp, run = tmp_path / "suite", tmp_path / "run"
    for b, in_segs, out_segs in (("old-narrow", [(1, 0.05)], [(1, 0.05), (2, 0.2)]),
                                 ("zero", [(1, 0.2)], [(1, 0.2), (2, 0), (3, 0.0), (4, 0.09)])):
        (inp / b).mkdir(parents=True)
        (inp / b / "input.kicad_pcb").write_text(board(*in_segs))
        (run / b / "s0").mkdir(parents=True)
        (run / b / "s0" / "routed.kicad_pcb").write_text(board(*out_segs))
    w = cr.width_scan(run, inp)
    assert w["boards_scanned"] == 2 and w["flagged"] == ["zero/s0"]  # the input's own 0.05 mm track is not new
    z = w["boards"]["zero/s0"]
    assert (z["new_tracks"], z["new_below_0.1"], z["new_zero"], z["new_min"]) == (3, 3, 2, 0.0)
    assert w["boards"]["old-narrow/s0"]["below_0.1"] == 1 and w["boards"]["old-narrow/s0"]["new_below_0.1"] == 0
    assert cr.width_scan(run, None)["flagged"] == ["old-narrow/s0", "zero/s0"]  # no inputs: all tracks count


@pytest.mark.skipif(not (V17.exists() and V16.exists()), reason="v17/v16 e3 dev reports not present")
def test_v17_vs_v16_e3_matches_pcb_9dk(tmp_path):
    out = tmp_path / "cmp.json"
    assert cr.main(["--new", str(V17), "--old", str(V16), "--out", str(out)]) == 0
    res = json.loads(out.read_text())
    assert res["n"] == 97 and res["wlt"] == [24, 60, 13]
    assert res["per_tier"]["T2"] == {"win": 2, "loss": 0} and res["rule_a"]["holds"]
    assert res["regressed"] == [] and res["mismatch"] == []
    assert sorted(cr.short(b) for b in res["changed"]) == ["pi-interface", "synth-L2-1"]
