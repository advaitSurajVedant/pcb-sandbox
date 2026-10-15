"""e9 (pcb-mrxc step 2a): the rule-set suites (eval/rs_cases.py, frozen by eval.rulesets freeze) and the designer-list
subtraction in eval.metrics (split_errors, designer_of, T3 and T3_all, teardrop count)."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from eval import e2e, metrics, rs_cases, sexpr
from eval.suites import build

BOARD = """(kicad_pcb (version 20240108) (generator "test")
 (net 0 "") (net 1 "A") (net 2 "B")
 (footprint "R" (layer "F.Cu") (uuid "fp1") (at 10 10 90) (property "Reference" "R1")
  (pad "1" smd rect (at 0 0) (size 1 1) (layers "F.Cu") (net 1 "A") (uuid "p1"))
  (pad "2" smd rect (at 2 0) (size 1 1) (layers "F.Cu") (net 2 "B") (uuid "p2")))
 (footprint "R" (layer "F.Cu") (uuid "fp2") (at 20 10) (property "Reference" "R2")
  (pad "1" smd rect (at 0 0) (size 1 1) (layers "F.Cu") (net 1 "A") (uuid "p3")))
 (segment (start 10 10) (end 15 10) (width 0.2) (layer "F.Cu") (net 1) (uuid "t1"))
 (via (at 15 10) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") (net 1) (uuid "v1"))
)"""


def _tree(text=BOARD):
    return sexpr.parse(text)


def _designer(tree, errors):
    owner, at = metrics.placement_of(tree)
    d_owner = {u: owner[u] for e in errors for u in e["items"] if u in owner}
    return {"errors": errors, "owner": d_owner, "at": {f: at[f] for f in set(d_owner.values())}, "capped_types": []}


def _v(t, *uuids, severity="error"):
    return {"type": t, "severity": severity, "items": [{"uuid": u} for u in uuids]}


def test_split_leaves_out_only_the_designers_own():
    tree = _tree()
    des = _designer(tree, [{"type": "courtyards_overlap", "items": ["fp1", "fp2"]},
                           {"type": "solder_mask_bridge", "items": ["p1", "p2"]}])
    rep = {"violations": [_v("courtyards_overlap", "fp2", "fp1"),     # same items, other order: left out
                          _v("solder_mask_bridge", "p1", "p2"),       # left out
                          _v("solder_mask_bridge", "p1", "p2"),       # a second one: the list holds one, counts
                          _v("clearance", "p1", "p2"),                # another type: counts
                          _v("solder_mask_bridge", "p1", "t1"),       # drawn copper: counts
                          _v("courtyards_overlap", "fp1", "fp2", severity="warning"),  # not an error at all
                          _v("lib_footprint_issues", "fp1")]}         # ENV type: never counted
    counted, left = metrics.split_errors(rep, des, tree)
    assert [v["type"] for v in left] == ["courtyards_overlap", "solder_mask_bridge"]
    assert [v["type"] for v in counted] == ["solder_mask_bridge", "clearance", "solder_mask_bridge"]
    assert metrics.split_errors(rep, None, tree) == (counted[:0] + [rep["violations"][i] for i in range(5)], [])


def test_split_counts_an_error_of_a_moved_part_or_a_drawn_item():
    tree = _tree()
    des = _designer(tree, [{"type": "courtyards_overlap", "items": ["fp1", "fp2"]},
                           {"type": "clearance", "items": ["p3", "v1"]}])
    moved = _tree(BOARD.replace("(at 20 10)", "(at 20.01 10)"))
    rep = {"violations": [_v("courtyards_overlap", "fp1", "fp2"), _v("clearance", "p3", "v1")]}
    counted, left = metrics.split_errors(rep, des, moved)
    assert len(counted) == 2 and not left  # fp2 moved; v1 is a via the router drew
    rotated = _tree(BOARD.replace("(at 10 10 90)", "(at 10 10 450)"))  # the same angle
    assert len(metrics.split_errors({"violations": rep["violations"][:1]}, des, rotated)[1]) == 1
    flipped = _tree(BOARD.replace('(footprint "R" (layer "F.Cu") (uuid "fp2")', '(footprint "R" (layer "B.Cu") (uuid "fp2")'))
    assert len(metrics.split_errors({"violations": rep["violations"][:1]}, des, flipped)[0]) == 1


def test_designer_of(tmp_path):
    inp = tmp_path / "input.kicad_pcb"
    inp.write_text(BOARD)
    assert metrics.designer_of(inp) is None
    inp.with_suffix(".kicad_dru").write_text(f"(version 1)\n{metrics.E9_DRU_MARK} (eval/rulesets.py)\n")
    with pytest.raises(ValueError, match="without its designer list"):
        metrics.designer_of(inp)
    inp.with_suffix(metrics.DESIGNER_SUFFIX).write_text(json.dumps({"errors": []}))
    with pytest.raises(ValueError, match="not a designer list"):
        metrics.designer_of(inp)
    inp.with_suffix(metrics.DESIGNER_SUFFIX).write_text(json.dumps({"errors": [], "owner": {}, "at": {}}))
    assert metrics.designer_of(inp)["errors"] == []
    assert metrics.DESIGNER_SUFFIX in e2e.CARRY_EXTS
    # placement rows need the frozen required connections and the layout file too (2b-ii: rows lacked layout)
    assert metrics.connectivity.REQUIRED_SUFFIX in e2e.CARRY_EXTS
    assert metrics.layout.LAYOUT_SUFFIX in e2e.CARRY_EXTS


def test_teardrop_count():
    t = metrics.teardrops(_tree())
    assert t == {"joints": 2, "teardrop_zones": 0, "without_teardrop": 2}  # t1 on pad p1 and on via v1
    drop = ('(zone (net 1) (net_name "A") (layer "F.Cu") (uuid "z1") (attr (teardrop (type padvia)))'
            ' (polygon (pts (xy 0 0) (xy 1 0) (xy 1 1))))')
    t = metrics.teardrops(_tree(BOARD[:-1] + drop + ")"))
    assert t == {"joints": 2, "teardrop_zones": 1, "without_teardrop": 1}
    assert "z1" in metrics.drawn_uuids(_tree(BOARD[:-1] + drop + ")"))


def test_overlay_refuses_a_changed_or_extra_file(tmp_path):
    rs_dir, case = tmp_path / "rs", tmp_path / "case"
    (rs_dir / "b").mkdir(parents=True)
    case.mkdir()
    (case / "input.kicad_pcb").write_text(BOARD)
    want = {"input.kicad_pcb": build.sha256(case / "input.kicad_pcb")}
    for n in rs_cases.OVERLAY:
        (rs_dir / "b" / n).write_text(n)
        want[n] = build.sha256(rs_dir / "b" / n)
    rs_cases.overlay({"id": "b", "sha256": want}, rs_dir, case)
    (case / "input.necks.json").write_text("{}")
    with pytest.raises(rs_cases.RSError, match="not listed"):
        rs_cases.overlay({"id": "b", "sha256": want}, rs_dir, case)
    (case / "input.necks.json").unlink()
    (rs_dir / "b" / "input.designer.json").write_text("changed")
    with pytest.raises(rs_cases.RSError, match="input.designer.json"):
        rs_cases.overlay({"id": "b", "sha256": want}, rs_dir, case)
    with pytest.raises(rs_cases.RSError, match="refused"):
        rs_cases._dest(rs_cases.SUITES / "x")


@pytest.mark.parametrize("suite", ["dev-v2-rs", "place-v2-rs"])
def test_frozen_rs_suites(suite):
    path = rs_cases.resolve(suite)
    rs, old, rs_dir = rs_cases.load(path)  # the old manifest's sha256, the same boards, four rs files each
    assert rs["evaluator"] == "e9" and rs["suite"] == suite and len(rs["boards"]) == {"dev-v2-rs": 56, "place-v2-rs": 35}[suite]
    for b in rs["boards"]:
        for n in rs_cases.OVERLAY:
            assert build.sha256(rs_dir / b["id"] / n) == b["sha256"][n], f"{b['id']}/{n}"
        assert metrics.E9_DRU_MARK in (rs_dir / b["id"] / "input.kicad_dru").read_text()
        assert sorted(p.name for p in (rs_dir / b["id"]).iterdir()) == sorted(rs_cases.OVERLAY)
    assert sorted(p.name for p in rs_dir.iterdir() if p.is_file()) == [f"{suite}.json"]


def test_designer_board_scores_clean_of_its_own_errors(tmp_path):
    """KiCad: the designer's own board scored against its rs input keeps every error in T3_all and none in T3; the
    same board with one named footprint moved 0.01 mm counts that footprint's errors again."""
    bid = "pcbench__AVR-ZIF-Programmer_AVR-ZIF-Programmer"
    rs, _old, rs_dir = rs_cases.load(rs_cases.resolve("dev-v2-rs"))
    if bid not in {b["id"] for b in rs["boards"]}:
        bid = next(b["id"] for b in rs["boards"]
                   if json.loads((rs_dir / b["id"] / "input.designer.json").read_text())["by_type"])
    case = next(c for c in rs_cases.cases(rs_cases.resolve("dev-v2-rs"), tmp_path / "cases") if c["id"] == bid)
    inp = Path(case["input"])
    des = json.loads(inp.with_suffix(".designer.json").read_text())
    n = len(des["errors"])
    t = metrics.tiers(inp, inp.parent / "reference.kicad_pcb")
    assert n > 0 and t["T3_drc_errors"] == 0 and t["T3_all"] == n == t["detail"]["left_out"]["n"]
    assert t["detail"]["rule_set"] is True and t["detail"]["track_width_limit"] == "rule set"
    fp = next(iter(des["at"]))
    tree = sexpr.parse((inp.parent / "reference.kicad_pcb").read_text())
    node = next(f for f in sexpr.children(tree, "footprint") if metrics.geom.uuid_of(f) == fp)
    at = sexpr.find(node, "at")
    at[1] = f"{float(at[1]) + 0.01:.4f}"
    moved = tmp_path / "moved.kicad_pcb"
    moved.write_text(sexpr.dump(tree) + "\n")
    t2 = metrics.tiers(inp, moved)
    named = sum(1 for e in des["errors"] if any(des["owner"].get(u) == fp for u in e["items"]))
    assert t2["T3_drc_errors"] >= 1 and t2["detail"]["left_out"]["n"] <= n - named
    shutil.rmtree(tmp_path / "cases")
