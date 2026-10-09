import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build_boardset as bb


def test_pick_rules(tmp_path):
    o, u = tmp_path / "o" / "a.kicad_pcb", tmp_path / "u" / "a.kicad_pcb"
    o.parent.mkdir(); u.parent.mkdir()
    assert bb.pick_rules(o, None, ".kicad_pro") == (None, "none")
    (u.parent / "a.kicad_pro").write_text("x")
    assert bb.pick_rules(o, u, ".kicad_pro") == (u.with_suffix(".kicad_pro"), "upgraded")
    assert bb.pick_rules(o, None, ".kicad_pro")[1] == "none"
    (o.parent / "a.kicad_pro").write_text("y")
    assert bb.pick_rules(o, u, ".kicad_pro") == (o.with_suffix(".kicad_pro"), "orig")
    assert bb.pick_rules(o, u, ".kicad_dru")[1] == "none"
