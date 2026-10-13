import importlib.util
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("swr", Path(__file__).resolve().parent.parent / "scripts" / "screen_width_riser.py")
swr = importlib.util.module_from_spec(spec)
sys.modules["swr"] = swr
spec.loader.exec_module(swr)


def ent(*d):
    return {"items": [{"description": x} for x in d], "type": "unconnected_items"}


def test_count_both_pad_forms_and_track_end():
    listed = [{"net": "/A"}, {"net": "/A"}, {"net": "/B"}, {"net": "/C"}]
    run1 = {"unconnected_items": [
        ent("Pad 1 [/A] of U1 on F.Cu", "Track [/A] on F.Cu, length 3 mm"),
        ent("PTH pad 2 [/A] of U1", "Via [/A] ..."),
        ent("Pad 3 [/B] of U1 on F.Cu", "Pad 1 [/B] of R1 on F.Cu"),
        ent("PTH pad 4 [/C] of U1", "Pad 1 [/C] of R2 on F.Cu"),
        ent("Pad 1 [GND] of R3 on F.Cu", "Track [GND] on In2.Cu")], "violations": []}
    assert swr.open_by_net(run1) == {"/A": 2, "/B": 1, "/C": 1, "GND": 1}
    c = swr.count(run1, run1, listed)
    assert c["closed_strict"] == 0 and c["open"] == 5 and c["listed"] == 4
    after = {"unconnected_items": [run1["unconnected_items"][0], run1["unconnected_items"][4]],
             "violations": [{"type": "silk_overlap"}]}
    c = swr.count(after, run1, listed)
    assert c["closed_strict"] == 3 and c["types"] == ["silk_overlap"]
    more = {"unconnected_items": run1["unconnected_items"] + [ent("Pad 9 [/B] of R9", "Track [/B] on F.Cu")], "violations": []}
    assert swr.count(more, run1, listed)["closed_strict"] == 0


def test_synthetic_removes_first_nets():
    listed = [{"net": "/A"}, {"net": "/B"}, {"net": "/C"}]
    run1 = {"unconnected_items": [ent("Pad 1 [/A] of U1"), ent("Pad 1 [/B] of U1"), ent("Pad 1 [/C] of U1")], "violations": []}
    s = swr.synthetic(run1, listed, first=2)
    assert len(s["unconnected_items"]) == 1
    assert swr.count(s, run1, listed)["closed_strict"] == 2


def test_edit_pro_moves_nets():
    pro = {"net_settings": {"classes": [{"name": "Default", "track_width": 0.5, "clearance": 0.2}],
                            "netclass_patterns": [{"netclass": "Default", "pattern": "/A"}, {"netclass": "Default", "pattern": "/Z"}]}}
    p = swr.edit_pro(pro, {"/A", "/B"})
    cl = {c["name"]: c for c in p["net_settings"]["classes"]}
    assert cl["escape02"]["track_width"] == 0.2 and cl["escape02"]["clearance"] == 0.2 and cl["Default"]["track_width"] == 0.5
    pat = {q["pattern"]: q["netclass"] for q in p["net_settings"]["netclass_patterns"]}
    assert pat == {"/A": "escape02", "/Z": "Default", "/B": "escape02"}
    assert pro["net_settings"]["netclass_patterns"][0]["netclass"] == "Default"


def test_classes_parse():
    t = '(network (class kicad_default "/A B" /C (circuit (use_via x)) (rule (width 500) (clearance 200))) (class e "/D" (rule (width 200) (clearance 200))))'
    c = swr.classes(t)
    assert c["kicad_default"]["nets"] == ["/A B", "/C"] and c["kicad_default"]["width"] == 500
    assert c["e"]["width"] == 200
