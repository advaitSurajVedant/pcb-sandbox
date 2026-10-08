import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from eval import sexpr  # noqa: E402
from router.fr_keepout import keepout, legalize  # noqa: E402

BOARD = ROOT / "runs/suites/smoke/carte_test/input.kicad_pcb"
UU = "11111111-1111-1111-1111-111111111111"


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
