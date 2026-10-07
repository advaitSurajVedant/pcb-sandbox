"""The Freerouting baseline adapter: routes the ecc83 fixture cleanly and reproducibly (one optimizer thread).

Reproducible means the same copper and zone fills; the files differ in item order and uuids, which KiCad assigns
at random when it imports the session.
"""
import shutil
from pathlib import Path

import pytest

from eval import geom, metrics, sexpr
from eval.baselines import freerouting
from eval.suites import build
from eval.tests.test_suites import BOARD

pytestmark = pytest.mark.skipif(not Path.home().joinpath("opt", "freerouting").exists()
                                and not shutil.which("java"), reason="Freerouting not installed")


def copper_fingerprint(board):
    t = sexpr.parse_file(board)
    cu = sorted(sexpr.dump([x for x in c if sexpr.head(x) != "uuid"]) for c in geom.copper(t))
    fills = sorted(sexpr.dump([x for x in z if sexpr.head(x) in geom.FILL_KINDS]) for z in sexpr.children(t, "zone"))
    return cu, fills


def test_freerouting_baseline_clean_and_deterministic(tmp_path):
    build.make_case(BOARD, tmp_path / "c")
    inp = tmp_path / "c" / "input.kicad_pcb"
    outs = []
    for k in ("a", "b"):
        out = tmp_path / k / "routed.kicad_pcb"
        out.parent.mkdir()
        info = freerouting.route(inp, out, budget_s=120)
        assert info["output"] == "routed" and info["fr_final"]["unrouted"] == 0
        outs.append(out)
    assert copper_fingerprint(outs[0]) == copper_fingerprint(outs[1])
    assert copper_fingerprint(outs[0])[0]
    t = metrics.tiers(inp, outs[0], reference=tmp_path / "c" / "reference.kicad_pcb")
    assert t["clean_pass"] and t["flags"] == [] and t["detail"]["copy_similarity"] < metrics.COPY_THRESHOLD


def test_session_import_keeps_off_grid_footprints_in_place(tmp_path):
    """KiCad applies the session's placement, rounded to the DSN's 0.1 um: StickHub failed T0 by 30 nm."""
    tree = sexpr.parse_file(BOARD)
    at = sexpr.children(sexpr.children(tree, "footprint")[0], "at")[0]
    at[1] = f"{float(at[1]) + 0.00003:.6f}"
    src = tmp_path / "src" / "offgrid.kicad_pcb"
    src.parent.mkdir()
    src.write_text(sexpr.dump(tree) + "\n")
    shutil.copyfile(BOARD.with_suffix(".kicad_pro"), src.with_suffix(".kicad_pro"))
    build.make_case(src, tmp_path / "c")
    inp, out = tmp_path / "c" / "input.kicad_pcb", tmp_path / "o" / "routed.kicad_pcb"
    out.parent.mkdir()
    info = freerouting.route(inp, out, budget_s=120)
    assert info["import"]["footprints_restored"] >= 1 and info["import"]["footprints_flipped"] == 0
    t = metrics.tiers(inp, out)
    assert t["T0_integrity_ok"], t["detail"].get("integrity")


def test_time_plan_leaves_grace_and_import_reserve():
    assert freerouting._hms(3725.9) == "01:02:05"
    for budget in (60, 300, 1800):
        hard, jt = freerouting.plan(budget, 5)
        assert 0 < jt <= hard - freerouting.GRACE_MIN_S and hard <= budget - 5 - freerouting.RESERVE_MIN_S
    assert freerouting.plan(300, 5) == (250.0, 200)
    assert freerouting.plan(30, 5)[1] < 5  # too little time: Freerouting is not started


def test_no_session_gives_the_unrouted_input(tmp_path):
    build.make_case(BOARD, tmp_path / "c")
    inp = tmp_path / "c" / "input.kicad_pcb"
    out = tmp_path / "o" / "routed.kicad_pcb"
    out.parent.mkdir()
    info = freerouting.route(inp, out, budget_s=freerouting.RESERVE_MIN_S + 1)  # no time left for Freerouting
    assert info["output"].startswith("unrouted")
    t = metrics.tiers(inp, out)
    assert t["T0_integrity_ok"] and t["T2_legal_completion"] == 0.0
