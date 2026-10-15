"""e9, pcb-mrxc 2b-0a: zones refilled under the rule set before DRC (eval/refill.py; lead ruling R2) and the board's
own rules read only from what the designer's file sets (eval/rulesets.designer_sets; ruling R1)."""
import copy
import shutil
from pathlib import Path

import pytest

from eval import drc, geom, metrics, refill, rulesets, sexpr
from eval.tests.conftest import BOARD

pytestmark = pytest.mark.skipif(not Path(refill.PCBNEW_PYTHON).is_file(), reason="no system python with pcbnew")
STALE = ("shorting_items", "clearance")


def _project(tmp_path: Path) -> Path:
    stem = tmp_path / "input.kicad_pcb"
    shutil.copyfile(BOARD, stem)
    shutil.copyfile(BOARD.with_suffix(".kicad_pro"), stem.with_suffix(".kicad_pro"))
    return stem


def _zone(tree):
    (z,) = refill.fillable(tree)
    return z


def _zone_hits(path: Path, rules_from: Path, zone_uuid: str) -> int:
    r = drc.run(path, rules_from=rules_from, severity_overrides=metrics.POLICY, return_report=True)
    return sum(1 for v in r["report"]["violations"] if v.get("type") in STALE
               and zone_uuid in {it.get("uuid") for it in v.get("items") or []})


def _shift_fill(zone, dx: float) -> None:
    """In place: move the zone's stored fill dx mm to the right, as a fill made for another layout would lie."""
    for f in zone:
        if sexpr.head(f) in geom.FILL_KINDS:
            for p in sexpr.find(f, "pts")[1:]:
                if sexpr.head(p) == "xy":
                    p[1] = f"{float(p[1]) + dx:.4f}"


def test_refill_fills_the_zone_and_is_deterministic(tmp_path):
    stem = _project(tmp_path)
    a, b = sexpr.parse_file(stem), sexpr.parse_file(stem)
    ra = refill.refill_tree(a, stem, tmp_path)
    refill.refill_tree(b, stem, tmp_path)
    assert ra["zones"] == ra["refilled"] == 1 and ra["pcbnew"]
    assert sexpr.dump(a) == sexpr.dump(b)
    fills = [c for c in _zone(a) if sexpr.head(c) in geom.FILL_KINDS]
    assert fills and sexpr.find(_zone(a), "fill")[1] == "yes"
    # nothing but the zone's fill changed
    plain = sexpr.parse_file(stem)
    _zone(a)[:] = [c for c in _zone(a) if sexpr.head(c) not in geom.FILL_KINDS]
    assert sexpr.dump([c for c in a if sexpr.head(c) != "zone"]) == sexpr.dump([c for c in plain if sexpr.head(c) != "zone"])


def test_a_stale_fill_errs_until_refilled(tmp_path):
    stem = _project(tmp_path)
    tree = sexpr.parse_file(stem)
    refill.refill_tree(tree, stem, tmp_path)
    zu = geom.uuid_of(_zone(tree))
    stale = copy.deepcopy(tree)
    _shift_fill(_zone(stale), 2.0)  # a stored fill made for another layout: over other nets' tracks and pads
    p = tmp_path / "stale.kicad_pcb"
    p.write_text(sexpr.dump(stale) + "\n")
    assert _zone_hits(p, stem, zu) > 0
    rec = refill.refill_tree(stale, stem, tmp_path)
    p.write_text(sexpr.dump(stale) + "\n")
    assert rec["refilled"] == 1 and _zone_hits(p, stem, zu) == 0


def test_rule_areas_are_not_filled_and_a_zone_needs_a_unique_uuid(tmp_path):
    stem = _project(tmp_path)
    tree = sexpr.parse_file(stem)
    z = _zone(tree)
    z.append(["keepout", ["tracks", "not_allowed"]])
    assert refill.refill_tree(tree, stem, tmp_path)["zones"] == 0
    tree = sexpr.parse_file(stem)
    _zone(tree)[:] = [c for c in _zone(tree) if sexpr.head(c) not in ("uuid", "tstamp")]
    with pytest.raises(refill.RefillError):
        refill.refill_tree(tree, stem, tmp_path)
    with pytest.raises(refill.RefillError):
        refill.check_version({"zones": 1, "pcbnew": "8.0.0"}, "9.0.8")


def test_only_what_the_designer_file_sets_is_the_boards_own_rule(tmp_path):
    raw = tmp_path / "raw.kicad_pcb"
    raw.write_text("(kicad_pcb (version 20171130) (host pcbnew 5.1.5) (setup (trace_min 0.2) (via_min_size 0.7)"
                   " (via_min_drill 0.35) (trace_clearance 0.2)))")
    own = rulesets.designer_sets(raw)
    assert own == {"min_track_width", "min_via_diameter", "min_through_hole_diameter"}
    pro = {"board": {"design_settings": {"rules": {"min_track_width": 0.2, "min_copper_edge_clearance": 0.5,
                                                   "min_hole_clearance": 0.25, "min_via_diameter": 0.7}}}}
    br = rulesets.board_rules(pro, own)
    assert br["min_copper_edge_clearance"] == {"value": 0.3, "own": 0.5, "reason": "fab standard",
                                               "designer_file_sets": False}
    assert br["min_hole_clearance"]["value"] == 0.25 and br["min_hole_clearance"]["reason"] == "fab standard"
    assert br["min_track_width"]["value"] == 0.2 and br["min_track_width"]["reason"] == "board's own stricter rule"
    assert br["min_via_diameter"]["value"] == 0.7
    raw.write_text("(kicad_pcb (version 20241229) (generator pcbnew) (setup))")
    assert rulesets.designer_sets(raw) == frozenset()
