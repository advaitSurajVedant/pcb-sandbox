import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from eval import sexpr  # noqa: E402
from router.fr_keepout import keepout, legalize  # noqa: E402

def test_power_layer_becomes_signal_unless_plane():
    dsn = ("(structure (layer top (type power) (property (index 0))) (layer bot (type signal))"
           " (plane GND (polygon bot 0 1 1 2 2 3 3)))")
    out, n = keepout.power_layers_to_signal(dsn)
    assert n == 1 and "(layer top (type signal)" in out
    dsn2 = dsn.replace("(polygon bot", "(polygon top")
    out2, n2 = keepout.power_layers_to_signal(dsn2)
    assert n2 == 0 and out2 == dsn2


BOARD = ROOT / "runs/suites/smoke/carte_test/input.kicad_pcb"
UU = "11111111-1111-1111-1111-111111111111"


def test_permissive_zone_keepouts_stripped():
    mm = ROOT / "runs/suites/smoke/multichannel_mixer/input.kicad_pcb"
    polys = keepout.permissive_zone_polygons(sexpr.parse_file(mm))
    assert len(polys) == 4
    coords = " ".join("%d %d" % q for q in sorted(next(iter(polys))))
    other = "(keepout \"\" (polygon F.Cu 0 1 1 2 2 3 1))"
    dsn = "(structure\n    (keepout \"\" (polygon F.Cu 0 " + coords + "))\n    " + other + "\n    (rule)\n)"
    out, n = keepout.strip_permissive_keepouts(dsn, polys)
    assert n == 1 and other in out and coords not in out


def test_netless_text_becomes_keepouts():
    items = keepout.netless_items(sexpr.parse_file(BOARD))
    assert items and all(i["layer"].endswith(".Cu") for i in items)
    pin = [i for i in items if i["kind"] == "gr_text"]
    assert len(pin) >= 2
    boxes = [i["box"] for i in pin]
    for cx, cy in ((113.03, 82.55), (113.03, 92.71)):
        assert any(b[0] < cx < b[2] and b[1] < cy < b[3] for b in boxes)


def test_patch_dsn_inserts_before_rule():
    dsn = "(pcb x\n  (structure\n    (layer F.Cu\n      (type signal)\n    )\n    (rule\n      (width 1)\n    )\n  )\n)\n"
    items = [{"layer": "F.Cu", "box": (1.0, 2.0, 3.0, 4.0)}]
    out = keepout.patch_dsn(dsn, items)
    assert '(keepout "" (polygon F.Cu 0 1000 -2000 3000 -2000 3000 -4000 1000 -4000))' in out
    assert out.index("keepout") < out.index("(rule")
    assert keepout.patch_dsn(dsn, []) == dsn


def test_offenders_only_routed_items():
    rep = {"violations": [
        {"type": "shorting_items", "severity": "error", "items": [{"uuid": "a"}, {"uuid": "in"}]},
        {"type": "clearance", "severity": "error", "excluded": True, "items": [{"uuid": "b"}]},
        {"type": "silk_overlap", "severity": "error", "items": [{"uuid": "c"}]}]}
    assert legalize.offenders(rep, {"a", "b", "c"}) == {"a"}


def test_legalize_deletes_track_across_netless_text(tmp_path):
    src = sexpr.parse_file(BOARD)
    net = sexpr.children(src, "net")[1][1]  # a real net id; the PIN1 text carries none
    seg = sexpr.parse(f'(segment (start 108 82.55) (end 118 82.55) (width 0.25) (layer "F.Cu") '
                      f'(net {net}) (uuid "{UU}"))')
    inp = tmp_path / "input.kicad_pcb"
    shutil.copyfile(BOARD, inp)
    shutil.copyfile(BOARD.with_suffix(".kicad_pro"), inp.with_suffix(".kicad_pro"))
    routed = tmp_path / "out.kicad_pcb"
    src.append(seg)
    routed.write_text(sexpr.dump(src))
    res = legalize.legalize(routed, inp)
    ids = {sexpr.find(c, "uuid")[1] for c in sexpr.parse_file(routed) if sexpr.head(c) == "segment"}
    assert UU not in ids
    assert res["deleted"] >= 1


def test_patch_dsn_uses_board_layer_names():
    dsn = ("(pcb x\n  (structure\n    (layer top_layer\n      (type signal)\n    )\n"
           "    (layer bottom_layer\n      (type signal)\n    )\n    (rule\n      (width 1)\n    )\n  )\n)\n")
    assert keepout.dsn_copper_layers(dsn) == ["top_layer", "bottom_layer"]
    items = [{"layer": "F.Cu", "box": (1.0, 2.0, 3.0, 4.0)}, {"layer": "B.Cu", "box": (1.0, 2.0, 3.0, 4.0)},
             {"layer": "In1.Cu", "box": (1.0, 2.0, 3.0, 4.0)}]
    out = keepout.patch_dsn(dsn, items)
    assert "polygon top_layer 0" in out and "polygon bottom_layer 0" in out
    assert "F.Cu" not in out and "In1.Cu" not in out


def test_clamp_dsn_raises_widths_clearances_and_vias():
    dsn = ("(pcb x\n  (structure\n    (rule\n      (width 200)\n      (clearance 250)\n"
           "      (clearance 62.5 (type smd_smd))\n    )\n  )\n  (library\n"
           '    (padstack "Via[0-1]_600:300_um"\n      (shape (circle F.Cu 600))\n      (shape (circle B.Cu 600))\n'
           "      (attach off)\n    )\n"
           '    (padstack "Round[A]Pad_1000_um"\n      (shape (circle F.Cu 1000))\n    )\n  )\n'
           "  (network (class a n1\n    (rule (width 500) (clearance 400))))\n)\n")
    out = keepout.clamp_dsn(dsn, {"min_track_width": 0.3, "min_clearance": 0.3, "min_via_diameter": 1.5})
    assert "(width 300)" in out and "(width 200)" not in out and "(width 500)" in out
    assert "(clearance 300)" in out and "(clearance 300 (type smd_smd))" in out and "(clearance 400)" in out
    assert out.count("(circle F.Cu 1500)") == 1 and "(circle B.Cu 1500)" in out
    assert "(circle F.Cu 1000)" in out  # pad padstacks untouched
    assert keepout.clamp_dsn(dsn, {}) == dsn


def test_board_minima_reads_pro_and_tolerates_missing(tmp_path):
    m = keepout.board_minima(BOARD.with_suffix(".kicad_pro"))
    assert m["min_track_width"] >= 0 and {"min_track_width", "min_clearance", "min_via_diameter", "min_copper_edge_clearance", "min_through_hole_diameter", "min_via_annular_width"} <= set(m)
    assert keepout.board_minima(tmp_path / "none.kicad_pro")["min_track_width"] == 0


def test_clamp_ses_widens_only_narrow_wires():
    ses = "(session x (resolution um 10) (wire (path F.Cu 1124 1 2 3 4)) (wire (path B.Cu 1500 1 2 3 4)))"
    out, n = keepout.clamp_ses(ses, 0.15)
    assert n == 1 and "(path F.Cu 1500 1 2" in out and "(path B.Cu 1500" in out
    assert keepout.clamp_ses(ses, 0) == (ses, 0)
