"""Pure parts of scoreboard/tools/e0_backfill_e10.py on made-up rows (no KiCad, no run folder, no scorer import),
and its tree guard on the main tree (no longer e10's content since e11 went live)."""
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("e0_backfill_e10", ROOT / "scoreboard/tools/e0_backfill_e10.py")
assert _spec is not None and _spec.loader is not None
bf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bf)


def tiers(t1=0, t3=0, t2=1.0, t3_all=3, flags=None, detail=None):
    return {"T0_integrity_ok": True, "T1_shorts": t1, "T2_legal_completion": t2, "T3_drc_errors": t3, "T3_all": t3_all,
            "T4_constraint_violations": None, "T5_wl_ratio": 1.5, "T5_vias": 4, "T5_runtime_s": 12.5,
            "clean_pass": t1 == 0 and t3 == 0 and t2 == 1.0, "flags": flags or [],
            "detail": {"error_types": {"clearance": 3}, "capped_types": []} if detail is None else detail}


def test_same_row():
    c = bf.compare(tiers(), {"tiers": tiers()})
    assert c == {"T1": True, "T3": True, "tiers_differ": [], "detail_differ": [], "status": "same"}


def test_t1_or_t3_off_by_one_differs():
    assert bf.compare(tiers(t3=1), {"tiers": tiers()})["status"] == "differs"
    assert bf.compare(tiers(t1=1), {"tiers": tiers()})["status"] == "differs"


def test_other_tiers_and_detail_listed_but_t1_t3_decide():
    c = bf.compare(tiers(t2=0.99), {"tiers": tiers()})
    assert c["status"] == "same" and c["tiers_differ"] == ["T2_legal_completion", "clean_pass"]
    c = bf.compare(tiers(detail={"error_types": {"clearance": 4}, "capped_types": []}), {"tiers": tiers()})
    assert c["status"] == "same" and c["detail_differ"] == ["error_types"]


def test_error_row_and_failed_replay():
    assert bf.compare(tiers(t1=None, t3=None), {"tiers": tiers(t1=None, t3=None)})["status"] == "error row"
    assert bf.compare(tiers(), {"error": "DRCError: x"}) == {"status": "replay failed"}


def test_recording_wrapper_keeps_each_call(tmp_path):
    def fake_run(board, rules_from=None, keep_json=None, **kw):
        Path(keep_json).write_text(json.dumps({"violations": [{"type": "clearance"}], "board": str(board)}))
        return {"report": {"violations": [{"type": "clearance"}]}}

    first, more = tmp_path / "b.drc.json", tmp_path / "b.more"
    bf.CALLS.clear()
    run = bf._recording_run(fake_run, first, more)
    run(tmp_path / "routed.kicad_pcb", rules_from="x")
    run(tmp_path / "tile0.kicad_pcb", rules_from="x")
    assert first.is_file() and (more / "1.json").is_file()
    assert [c["file"] for c in bf.CALLS] == ["b.drc.json", "b.more/1.json"] and bf.CALLS[1]["violations"] == 1
    with pytest.raises(RuntimeError):
        run(tmp_path / "x.kicad_pcb", keep_json=tmp_path / "theirs.json")


def test_main_tree_is_not_e10():
    v = bf.tree_verdict(ROOT)
    assert v["pass"] is False and v["content"] is None and v["releases_has_e10_line"] is True


def test_runs_table_order():
    assert list(bf.RUNS) == ["fr-keepout@v37-e10-r1", "fr-keepout@v34-e10-r1"]
