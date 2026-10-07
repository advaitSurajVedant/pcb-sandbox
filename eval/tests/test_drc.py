"""eval.drc against real kicad-cli runs on the ecc83-pp fixture (about 0.5 s per run)."""
from __future__ import annotations

import pytest

from eval import drc
from eval.sexpr import Q

from .conftest import BOARD, add_short, strip_tracks, strip_zone_fills


@pytest.fixture(scope="module")
def original():
    return drc.run(BOARD)


def test_original_is_clean(original):
    r = original
    assert r["kicad_version"].split(".")[0] in ("9", "10")
    assert (r["shorts"], r["errors"], r["unconnected"], r["excluded"]) == (0, 0, 0, 0)
    assert r["runtime_s"] < 30
    assert set(r) >= {"kicad_version", "errors", "warnings", "shorts", "unconnected", "excluded", "by_type"}
    assert ".kicad_pro" in r["rules_files"]


def test_added_segment_joining_two_nets_is_a_short(variant):
    r = drc.run(variant("short", add_short))
    assert r["shorts"] >= 1
    assert sum(r["by_type"].get(t, {}).get("error", 0) for t in drc.SHORT_TYPES) == r["shorts"]
    assert r["errors"] >= r["shorts"]


def test_removed_tracks_leave_unconnected(variant):
    r = drc.run(variant("notracks", strip_tracks))
    assert r["unconnected"] > 0 and r["shorts"] == 0


def test_stored_zone_fills_are_used(variant):
    # kicad-cli 9.0.8 does not refill zones: GND is connected only through the stored fill on this board
    r = drc.run(variant("nofill", strip_zone_fills))
    assert r["unconnected"] > 0


def test_rules_from_input_defeats_ignored_severity(variant):
    def pro(pj):
        pj["board"]["design_settings"]["rule_severities"]["shorting_items"] = "ignore"
    hacked = variant("hacked", add_short, pro=pro)
    own = drc.run(hacked)
    assert "shorting_items" in own["ignored_rules"]
    judged = drc.run(hacked, rules_from=BOARD)
    assert judged["shorts"] >= 1
    assert judged["rules_files"][".kicad_pro"]["path"] == str(BOARD.with_suffix(".kicad_pro").resolve())


def test_input_directory_not_written(variant):
    p = variant("ro")
    before = sorted(x.name for x in p.parent.iterdir())
    drc.run(p)
    assert sorted(x.name for x in p.parent.iterdir()) == before


def test_summarize_counts_excluded_separately():
    rep = {"kicad_version": "9.0.8",
           "violations": [
               {"type": "clearance", "severity": "error", "items": []},
               {"type": "clearance", "severity": "error", "excluded": True, "items": []},
               {"type": "shorting_items", "severity": "exclusion", "items": []},
               {"type": "shorting_items", "severity": "error", "items": []},
               {"type": "silk_overlap", "severity": "warning", "items": []}],
           "unconnected_items": [{"type": "unconnected_items", "severity": "error", "items": []}],
           "schematic_parity": []}
    s = drc.summarize(rep)
    assert (s["errors"], s["warnings"], s["shorts"], s["excluded"], s["unconnected"]) == (2, 1, 1, 2, 1)
    assert s["by_type"]["clearance"] == {"error": 1, "excluded": 1}
    assert s["by_type"]["unconnected_items"] == {"error": 1}


def test_missing_board_raises(tmp_path):
    with pytest.raises(drc.DRCError):
        drc.run(tmp_path / "nope.kicad_pcb")


def test_garbage_board_raises(tmp_path):
    p = tmp_path / "junk.kicad_pcb"
    p.write_text("(kicad_pcb (version 1")
    with pytest.raises(drc.DRCError):
        drc.run(p)


def test_reproducible(original):
    again = drc.run(BOARD)
    drop = ("runtime_s",)
    assert {k: v for k, v in again.items() if k not in drop} == {k: v for k, v in original.items() if k not in drop}


def test_severity_overrides_force_errors_without_touching_sources(variant):
    b = variant("float", lambda t: t.append(["segment", ["start", "150", "128"], ["end", "152", "128"],
                                              ["width", "0.25"], ["layer", Q("F.Cu")], ["net", "12"],
                                              ["uuid", Q("aaaaaaaa-0000-0000-0000-000000000009")]]))
    before = b.with_suffix(".kicad_pro").read_bytes()
    assert drc.run(b)["by_type"]["track_dangling"] == {"warning": 1}
    r = drc.run(b, severity_overrides={"track_dangling": "error"})
    assert r["by_type"]["track_dangling"] == {"error": 1} and r["severity_overrides"] == {"track_dangling": "error"}
    assert b.with_suffix(".kicad_pro").read_bytes() == before


def test_all_track_errors_flag_is_used():
    assert "--all-track-errors" in drc.FLAGS
