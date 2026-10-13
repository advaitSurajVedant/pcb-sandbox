"""pcb-vbyw: the class edit of scripts/screen_width_riser_dw.py (no routing, no KiCad)."""
import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import screen_width_riser_dw as dw  # noqa: E402


def _pro():
    base = {"name": "Default", "track_width": 0.5, "clearance": 0.2, "via_diameter": 0.8, "via_drill": 0.4}
    return {"net_settings": {"classes": [copy.deepcopy(base), {"name": "wide", "track_width": 0.3}],
                             "netclass_patterns": [{"netclass": "Default", "pattern": "A"},
                                                   {"netclass": "wide", "pattern": "Z"}]},
            "other": {"k": 1}}


def test_edit_moves_nets_and_copies_default():
    pro = _pro()
    before = copy.deepcopy(pro)
    out = dw.edit_pro_classes(pro, {0.25: {"A", "B"}, 0.275: {"C"}}, "dnet")
    assert pro == before  # input untouched
    names = [c["name"] for c in out["net_settings"]["classes"]]
    assert names == ["Default", "dnet_250", "dnet_275", "wide"]
    c = next(c for c in out["net_settings"]["classes"] if c["name"] == "dnet_250")
    assert c["track_width"] == 0.25 and c["clearance"] == 0.2 and c["via_diameter"] == 0.8 and c["via_drill"] == 0.4
    pats = {q["pattern"]: q["netclass"] for q in out["net_settings"]["netclass_patterns"]}
    assert pats == {"A": "dnet_250", "B": "dnet_250", "C": "dnet_275", "Z": "wide"}
    assert out["other"] == before["other"]
    assert out["net_settings"]["classes"][0] == before["net_settings"]["classes"][0]


def test_word_thresholds():
    ok = {"closed_strict": 30, "open": 19, "types": ["a"]}
    wd = {"all_listed_one_width": True, "off_nets": {}}
    assert dw.word(ok, True, 0, wd, {"a"}, "DESIGNER")[0] == "DESIGNER-PASS"
    assert dw.word({**ok, "closed_strict": 7}, True, 0, wd, {"a"}, "DESIGNER")[0] == "DESIGNER-NULL"
    assert dw.word({**ok, "closed_strict": 20}, True, 0, wd, {"a"}, "BOARD")[0] == "BOARD-PART"
    w, side = dw.word(ok, False, 0, wd, {"a"}, "DESIGNER")
    assert w == "DESIGNER-PART" and side == ["T0 false"]
    assert dw.word({**ok, "types": ["a", "b"]}, True, 0, wd, {"a"}, "DESIGNER")[0] == "DESIGNER-PART"
