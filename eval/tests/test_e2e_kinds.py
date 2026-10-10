"""Row breakdowns of the end-to-end score (eval/e2e_kinds.py): pad_conflicts, t1_kinds, t3_kinds. e6 draft."""
from __future__ import annotations

import json
import shutil

import pytest

from eval import e2e, e2e_kinds, metrics, sexpr
from eval.tests import p0_fixtures

BOARD = """(kicad_pcb (version 20241229) (generator "pcbnew")
 (net 0 "") (net 1 "GND") (net 2 "VCC") (net 3 "SIG")
 (footprint "x:J" (layer "B.Cu") (uuid "fp-j1") (at 10 10) (property "Reference" "J1" (at 0 0) (layer "B.SilkS"))
  (pad "1" thru_hole circle (at 0 0) (size 1.7 1.7) (drill 1) (layers "*.Cu") (net 1 "GND") (uuid "j1-1"))
  (pad "2" thru_hole circle (at 2.54 0) (size 1.7 1.7) (drill 1) (layers "*.Cu") (net 2 "VCC") (uuid "j1-2")))
 (footprint "x:J" (layer "F.Cu") (uuid "fp-j2") (at 30 10) (property "Reference" "J2" (at 0 0) (layer "F.SilkS"))
  (pad "1" thru_hole circle (at 0 0) (size 1.7 1.7) (drill 1) (layers "*.Cu") (net 3 "SIG") (uuid "j2-1")))
 (footprint "x:U" (layer "F.Cu") (uuid "fp-u1") (at 10 10) (property "Reference" "U1" (at 0 0) (layer "F.SilkS"))
  (pad "1" smd rect (at 0 0) (size 1 1) (layers "F.Cu") (net 3 "SIG") (uuid "u1-1"))
  (pad "2" smd rect (at 2.54 0) (size 1 1) (layers "F.Cu") (net 1 "GND") (uuid "u1-2")))
 (footprint "x:R" (layer "F.Cu") (uuid "fp-r1") (at 20 10) (property "Reference" "R1" (at 0 0) (layer "F.SilkS"))
  (pad "1" smd rect (at 0 0) (size 1 1) (layers "F.Cu") (net 2 "VCC") (uuid "r1-1")))
 (segment (start 0 0) (end 5 0) (width 0.25) (layer "F.Cu") (net 2) (uuid "seg-1"))
 (segment (start 0 1) (end 5 1) (width 0.25) (layer "F.Cu") (net 3) (uuid "seg-2"))
 (via (at 5 0) (size 0.8) (drill 0.4) (layers "F.Cu" "B.Cu") (net 2) (uuid "via-1"))
 (zone (net 1) (net_name "GND") (layer "B.Cu") (uuid "zone-1") (polygon (pts (xy 0 0) (xy 1 0) (xy 1 1))))
)"""
FIXED = {"fp-j1", "fp-j2"}  # U1 and R1 are free


def _v(kind, a, b, sev="error", desc=""):
    return {"type": kind, "severity": sev, "description": desc, "items": [{"uuid": a}, {"uuid": b}]}


@pytest.fixture(scope="module")
def items():
    tree = sexpr.parse(BOARD)
    return {**e2e_kinds.board_items(tree), "nets": metrics.item_nets(tree)}


def test_board_items_names_pads_by_footprint_and_router_copper_by_kind(items):
    assert items["refs"] == {"fp-j1": "J1", "fp-j2": "J2", "fp-u1": "U1", "fp-r1": "R1"}
    k = items["kinds"]
    assert k["j1-2"] == ("pad", "fp-j1") and k["u1-1"] == ("pad", "fp-u1") and k["fp-r1"] == ("footprint", "fp-r1")
    assert (k["seg-1"], k["via-1"], k["zone-1"]) == (("track", None), ("via", None), ("zone", None))
    assert e2e_kinds.free_of(items, FIXED) == {"fp-u1", "fp-r1"}


def test_pad_conflicts_counts_pads_of_two_footprints_with_a_free_one(items):
    free = e2e_kinds.free_of(items, FIXED)
    report = {"violations": [
        _v("shorting_items", "j1-1", "u1-1"),        # through-hole pad of a fixed part on a free part's pad: counts
        _v("hole_clearance", "j1-2", "u1-2"),        # counts
        _v("clearance", "u1-1", "r1-1", "warning"),  # two free parts, any severity: counts
        _v("clearance", "j1-1", "j2-1"),             # two fixed parts: the input's own, not the placement's
        _v("clearance", "u1-1", "u1-2"),             # one footprint
        _v("clearance", "u1-1", "seg-1"),            # a track: not pad to pad
        _v("shorting_items", "u1-1", "nope"),        # unknown item
        _v("courtyards_overlap", "fp-u1", "fp-r1"),  # P0's own rule, another type
    ]}
    pc = e2e_kinds.pad_conflicts(report, items, free)
    assert pc["n"] == 3 and pc["by_type"] == {"clearance": 1, "hole_clearance": 1, "shorting_items": 1}
    assert pc["pairs"] == ["J1/U1", "R1/U1"] and pc["n_pairs"] == 2 and pc["capped_types"] == []
    assert e2e_kinds.pad_conflicts({"violations": []}, items, free)["n"] == 0
    assert e2e_kinds.pad_conflicts(report, items, set())["n"] == 0  # nothing free: nothing a placement did


def test_pad_conflicts_flags_a_capped_type(items):
    report = {"violations": [_v("clearance", "j1-1", "u1-1")] * metrics.VIOLATION_CAP}
    pc = e2e_kinds.pad_conflicts(report, items, {"fp-u1"})
    assert pc["n"] == metrics.VIOLATION_CAP and pc["capped_types"] == ["clearance"]


def test_t1_kinds_split_the_contacts_t1_counts(items):
    report = {"violations": [
        _v("shorting_items", "j1-1", "u1-1"),                                     # GND on SIG, pad to pad
        _v("clearance", "j1-2", "u1-2", desc="clearance 0.2 mm; actual 0.0000 mm"),  # VCC on GND, pad to pad
        _v("shorting_items", "seg-1", "u1-1"),                                    # track on pad
        _v("tracks_crossing", "seg-1", "seg-2"),                                  # track on track
        _v("shorting_items", "via-1", "zone-1"),                                  # via on zone
        _v("clearance", "seg-2", "r1-1", desc="clearance 0.2 mm; actual 0.1000 mm"),  # near, not touching: no short
        _v("shorting_items", "j1-1", "u1-2"),                                     # GND on GND: one net, no short
        _v("shorting_items", "u1-1", "u1-2"),                                     # two pads of ONE footprint: other
    ]}
    k = e2e_kinds.t1_kinds(report, items["nets"], items)
    assert k == {"pad_to_pad": 2, "with_track_via_zone": 3, "other": 1, "netless_bridges": 0, "total": 6}
    assert k["total"] == metrics.count_shorts(report, items["nets"])[0]  # the tier's own count


def test_t3_kinds_split_courtyard_overlaps_by_fixed_and_free(items):
    free = e2e_kinds.free_of(items, FIXED)
    report = {"violations": [
        _v("courtyards_overlap", "fp-j1", "fp-j2"), _v("courtyards_overlap", "fp-j1", "fp-j2"),
        _v("courtyards_overlap", "fp-j1", "fp-u1"),
        _v("courtyards_overlap", "fp-u1", "fp-r1", "warning"),  # not an error: T3 does not count it
        _v("clearance", "seg-1", "seg-2"),
    ]}
    k = e2e_kinds.t3_kinds({"courtyards_overlap": 3, "clearance": 1}, report, free)
    assert k == {"by_type": {"clearance": 1, "courtyards_overlap": 3},
                 "courtyards_overlap": {"fixed_fixed": 2, "with_free": 1}}


# ---------------------------------------------------------------- in the row (eval.e2e.score), router stubbed

TIERS = {"evaluator": "e5", "T0_integrity_ok": True, "T1_shorts": 1, "T2_legal_completion": 0.9, "T3_drc_errors": 2,
         "T4_constraint_violations": None, "T5_wl_ratio": 1.7, "T5_vias": 4, "T5_runtime_s": 12.5,
         "clean_pass": False, "flags": ["T1", "T3"],
         "detail": {"wirelength_mm": 50.0, "error_types": {"shorting_items": 1, "courtyards_overlap": 1}}}


def test_row_fields_do_not_change_p0_or_the_tiers(tmp_path_factory, tmp_path, monkeypatch):
    fx = p0_fixtures.build(tmp_path_factory.mktemp("p0kinds"))
    placed = fx["cases"]["reference"]
    tree = sexpr.parse_file(placed)
    it = e2e_kinds.board_items(tree)
    fixed_u = e2e.placement.load_fixed(fx["fixed"])
    free = sorted(e2e_kinds.free_of(it, fixed_u))
    fixed_fp = sorted(u for u in it["refs"] if u in fixed_u)
    pads = {fp: [u for u, k in it["kinds"].items() if k == ("pad", fp)] for fp in (free[0], free[1])}
    routed_report = {"violations": [_v("shorting_items", pads[free[0]][0], pads[free[1]][0]),
                                    _v("courtyards_overlap", fixed_fp[0], free[0])]}
    nets = metrics.item_nets(tree)
    short = nets[pads[free[0]][0]] != nets[pads[free[1]][0]] and all(nets[pads[f][0]] for f in pads)

    def route(placed_board, work, pin):
        shutil.copyfile(placed_board, work / "routed.kicad_pcb")
        return {"status": "ok", "wall_s": 12.5, "routed": work / "routed.kicad_pcb"}

    def keep(routed, placed_board, dest):
        dest.write_text(json.dumps(routed_report))

    monkeypatch.setattr(e2e.metrics, "tiers", lambda *a, **k: json.loads(json.dumps(TIERS)))
    monkeypatch.setattr(e2e, "keep_routed_drc", keep)
    row = e2e.score(fx["cases"]["input"], fx["fixed"], placed, tmp_path, route_fn=route)
    assert row["P0_ok"] is True and "kinds_error" not in row
    assert {k: row["tiers"][k] for k in TIERS if k != "detail"} == {k: v for k, v in TIERS.items() if k != "detail"}
    assert row["pad_conflicts"] == 0 and row["pad_conflicts_detail"]["by_type"] == {}  # the human reference
    assert row["t1_kinds"]["pad_to_pad"] == int(short) and row["t1_kinds"]["with_track_via_zone"] == 0
    assert ("differs_from_T1" in row["t1_kinds"]) == (row["t1_kinds"]["total"] != 1)
    assert row["t3_kinds"] == {"by_type": {"courtyards_overlap": 1, "shorting_items": 1},
                               "courtyards_overlap": {"fixed_fixed": 0, "with_free": 1}}
    # a P0 failure still reports what the placed board holds, and stays void
    bad = e2e.score(fx["cases"]["input"], fx["fixed"], fx["cases"]["overlap"], tmp_path / "bad", route_fn=route)
    assert bad["P0_ok"] is False and bad["tiers"]["T2_legal_completion"] == 0.0 and "pad_conflicts" in bad
    assert "t1_kinds" not in bad and "t3_kinds" not in bad
