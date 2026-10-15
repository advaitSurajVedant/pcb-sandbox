"""e9 (pcb-mrxc R9-R11): KiCad's per-type report limits (metrics.type_cap, capped_types, cap_split), the add-only
completion of a routed board's report (metrics.complete_report) and the tile completions (rulesets.complete_types,
complete_capped): on a board under every limit a tiling gives KiCad's whole-board list, no more, no less."""
from __future__ import annotations

import random
import shutil
from collections import Counter

import pytest

from eval import drc, metrics, rulesets, sexpr
from eval.tests.conftest import BOARD, PRO, add_short


def _v(t, *uuids, severity="error", desc=""):
    return {"type": t, "severity": severity, "description": desc, "items": [{"uuid": u} for u in uuids]}


def _report(**by_type):
    return {"by_type": by_type, "report": {"violations": []}}


def test_type_cap_is_kicads_limit_per_type():
    assert metrics.type_cap("clearance") == 499 and metrics.type_cap("unconnected_items") == 499
    assert metrics.type_cap("solder_mask_bridge") == metrics.VIOLATION_CAP == 199
    assert metrics.type_cap("any_new_type") == 199


def test_capped_types_reads_every_severity_and_leaves_out_unconnected():
    r = _report(clearance={"error": 400, "warning": 98}, solder_mask_bridge={"error": 150, "excluded": 49},
                annular_width={"error": 198}, unconnected_items={"error": 499}, track_dangling={"warning": 200})
    assert metrics.capped_types(r) == ["solder_mask_bridge", "track_dangling"]  # clearance 498 < 499
    r["by_type"]["clearance"]["error"] = 401
    assert metrics.capped_types(r) == ["clearance", "solder_mask_bridge", "track_dangling"]


def test_cap_split_tiles_what_tiles_can_complete_and_ignores_warnings_and_library_types():
    r = _report(clearance={"error": 499}, track_dangling={"error": 199}, silk_overlap={"warning": 199},
                lib_footprint_issues={"error": 199}, courtyards_overlap={"excluded": 199})
    tile, other = metrics.cap_split(r)
    assert tile == ["clearance", "courtyards_overlap"] and other == ["track_dangling"]
    assert set(tile) <= rulesets.TILE_TYPES and not set(other) & rulesets.TILE_TYPES


def test_complete_report_only_adds_and_sorts(monkeypatch, tmp_path):
    first = [_v("clearance", "b", "a", desc="x"), _v("clearance", "a", "b", desc="y"), _v("clearance", "c", "d")]
    tiles = [_v("clearance", "a", "b"), _v("clearance", "c", "d"), _v("clearance", "c", "d", desc="z"),
             _v("clearance", "e", "f")]
    monkeypatch.setattr(rulesets, "complete_types",
                        lambda tree, inp, types, workdir: {"violations": tiles, "record": {"types": types}})
    out, added, rec = metrics.complete_report({"report": {"violations": first}}, None, None, tmp_path, ["clearance"])
    assert [metrics._vkey(v) for v in added] == [("clearance", ("c", "d")), ("clearance", ("e", "f"))]
    assert Counter(map(metrics._vkey, out)) == Counter(map(metrics._vkey, first + added))
    assert all(any(o is f for o in out) for f in first)  # every entry of the report stays, as it was
    assert rec["added"] == 2 and rec["violations"] == 4 and rec["types"] == ["clearance"]
    assert out == sorted(out, key=rulesets.vsort)


def test_vsort_gives_one_order_whatever_kicad_returns():
    vs = [_v("clearance", "b", "a", desc="2"), _v("clearance", "a", "b", desc="1"), _v("annular_width", "z"),
          _v("clearance", "a", "c"), _v("clearance", "a", "b", desc="1", severity="warning")]
    for seed in range(5):
        shuffled = vs[:]
        random.Random(seed).shuffle(shuffled)
        assert sorted(shuffled, key=rulesets.vsort) == sorted(vs, key=rulesets.vsort)


def test_complete_types_refuses_a_connectivity_type(tmp_path):
    with pytest.raises(RuntimeError, match="not tile types"):
        rulesets.complete_types([], None, ["track_dangling"], tmp_path)


@pytest.fixture(scope="module")
def shorted(tmp_path_factory):
    """The demo board with one shorting track, its whole-board KiCad report under the scorer's severities."""
    d = tmp_path_factory.mktemp("caps")
    shutil.copyfile(PRO, d / "b.kicad_pro")
    tree = sexpr.parse(BOARD.read_text())
    add_short(tree)
    (d / "b.kicad_pcb").write_text(sexpr.dump(tree) + "\n")
    r = drc.run(d / "b.kicad_pcb", rules_from=d / "b.kicad_pcb", severity_overrides=metrics.POLICY,
                return_report=True)
    return d, tree, r


def test_tiles_give_the_whole_boards_list_when_no_type_is_at_its_limit(shorted, tmp_path):
    d, tree, whole = shorted
    vs = whole["report"].get("violations") or []
    types = sorted({v["type"] for v in vs} & rulesets.TILE_TYPES)
    assert types and not metrics.capped_types(whole)
    comp = rulesets.complete_types(tree, d / "b.kicad_pcb", types, tmp_path / "t")
    assert Counter(map(metrics._vkey, comp["violations"])) == Counter(metrics._vkey(v) for v in vs if v["type"] in types)
    assert comp["violations"] == sorted(comp["violations"], key=rulesets.vsort)
    assert all(comp["record"][t]["splits"] == 0 and comp["record"][t]["tiles"] >= 2 for t in types)


def test_designer_tiles_give_the_whole_boards_errors(shorted, tmp_path):
    d, tree, whole = shorted
    errs = rulesets._counted(whole)
    types = sorted({e["type"] for e in errs if any(u in rulesets.pad_spots(tree)[0] for u in e["items"])})
    assert types
    comp = rulesets.complete_capped(tree, d / "b.kicad_pcb", types, tmp_path / "t")
    want = Counter((e["type"], tuple(e["items"])) for e in errs if e["type"] in types)
    assert Counter((e["type"], tuple(e["items"])) for e in comp["errors"]) == want
