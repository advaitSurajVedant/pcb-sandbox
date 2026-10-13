"""scoreboard/tools/track_width_readings.py on made-up boards: the join by pad, each reading with a case that must
flag and a case that must not, the control, and the old board form the scorer's geom module does not read."""
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_s = importlib.util.spec_from_file_location("track_width_readings", ROOT / "scoreboard/tools/track_width_readings.py")
M = importlib.util.module_from_spec(_s)
sys.modules["track_width_readings"] = M
_s.loader.exec_module(M)


def modern(tmp_path, name, fps, segs, vias=()):
    nets = sorted({n for _, ps in fps for _, n in ps if n} | {s[0] for s in segs if s[0]})
    ids = {n: i + 1 for i, n in enumerate(nets)}
    out = ['(kicad_pcb (version 20241229) (generator "t")', '(net 0 "")'] + [f'(net {i} "{n}")' for n, i in ids.items()]
    for ref, ps in fps:
        pads = " ".join(f'(pad "{num}" smd rect (at 0 0) (size 1 1) (layers "F.Cu")'
                        + (f' (net {ids[n]} "{n}")' if n else "") + ")" for num, n in ps)
        out.append(f'(footprint "x" (layer "F.Cu") (at 0 0) (property "Reference" "{ref}") {pads})')
    for n, w, lay, x1, y1, x2, y2 in segs:
        out.append(f'(segment (start {x1} {y1}) (end {x2} {y2}) (width {w}) (layer "{lay}") (net {ids[n] if n else 0}))')
    for n, x, y in vias:
        out.append(f'(via (at {x} {y}) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") (net {ids[n]}))')
    p = tmp_path / name
    p.write_text("\n".join(out) + "\n)\n")
    return p


def old(tmp_path, name, fps, segs):
    """KiCad 4 form: (module ...), fp_text reference, net names without quotes."""
    nets = sorted({n for _, ps in fps for _, n in ps if n} | {s[0] for s in segs if s[0]})
    ids = {n: i + 1 for i, n in enumerate(nets)}
    out = ["(kicad_pcb (version 4) (host pcbnew x)", '(net 0 "")'] + [f"(net {i} {n})" for n, i in ids.items()]
    for ref, ps in fps:
        pads = " ".join(f"(pad {num} smd rect (at 0 0) (size 1 1) (layers F.Cu)" + (f" (net {ids[n]} {n})" if n else "")
                        + ")" for num, n in ps)
        out.append(f"(module x (layer F.Cu) (at 0 0) (fp_text reference {ref} (at 0 0) (layer F.SilkS)) {pads})")
    for n, w, lay, x1, y1, x2, y2 in segs:
        out.append(f"(segment (start {x1} {y1}) (end {x2} {y2}) (width {w}) (layer {lay}) (net {ids[n] if n else 0}))")
    p = tmp_path / name
    p.write_text("\n".join(out) + "\n)\n")
    return p


FPS = [("R1", [("1", "A"), ("2", "B")]), ("R2", [("1", "A"), ("2", "B")]), ("U1", [("1", "A"), ("2", "C")])]
OLD_FPS = [("R1", [("1", "SIG"), ("2", "GND")]), ("R2", [("1", "SIG"), ("2", "GND")]), ("U1", [("1", "SIG"), ("2", "+5V")])]


def designer(tmp_path, segs=None):
    return M.read_board(old(tmp_path, "raw.kicad_pcb", OLD_FPS, segs if segs is not None else [
        ("SIG", 0.4, "F.Cu", 0, 0, 5, 0), ("GND", 0.25, "F.Cu", 0, 1, 5, 1), ("+5V", 0.6, "F.Cu", 0, 2, 5, 2)]))


def ours(tmp_path, segs, vias=(), fps=FPS, name="routed.kicad_pcb"):
    return M.read_board(modern(tmp_path, name, fps, segs, vias))


def test_old_form_is_read_and_joined_by_pad_not_by_name(tmp_path):
    ref = designer(tmp_path)
    assert ref.key_net[("R1", "1")] == "SIG" and ref.key_net[("U1", "2")] == "+5V"
    assert {p.net for p in ref.pieces} == {"SIG", "GND", "+5V"} and ref.pads_on_net["SIG"] == 3
    b = ours(tmp_path, [("A", 0.4, "F.Cu", 0, 0, 5, 0)])
    joined, unjoined = M.join(b, ref)
    assert joined == {"A": "SIG", "B": "GND", "C": "+5V"} and unjoined == {}


def test_r1_flags_narrower_only_beyond_tolerance(tmp_path):
    ref = designer(tmp_path)
    b = ours(tmp_path, [("A", 0.3, "F.Cu", 0, 0, 5, 0), ("A", 0.3995, "F.Cu", 5, 0, 9, 0), ("B", 0.25, "F.Cu", 0, 1, 5, 1),
                        ("C", 0.2, "F.Cu", 0, 2, 5, 2)])
    r = M.readings(b, ref)
    assert r["R1-NET"] == {"nets": 2, "pieces": 2, "connections": 2}   # A: 1 of 2 pieces, 2 connections; C: 1 pad
    assert r["R1-BOARD"] == {"nets": 1, "pieces": 1, "connections": 0}  # only the 0.2 piece is under the board's 0.25
    assert r["connections"] == 3 and r["reference_min_mm"] == 0.25
    assert r["OURS-WIDER"]["nets"] == 0


def test_control_reads_zero_r1_and_counts_the_designers_own_widths(tmp_path):
    ref = designer(tmp_path, [("SIG", 0.4, "F.Cu", 0, 0, 5, 0), ("SIG", 0.2, "F.Cu", 5, 0, 6, 0), ("SIG", 0.4, "F.Cu", 6, 0, 9, 0),
                              ("GND", 0.25, "F.Cu", 0, 1, 5, 1)])
    r = M.readings(ref, ref)
    assert r["R1-BOARD"]["pieces"] == 0 and r["R1-NET"]["pieces"] == 0 and r["unjoined"] == 0
    assert r["R2-NET"]["nets"] == 1 and r["R2-NECK"] == {"nets": 1, "pieces": 1, "connections": 2}
    assert r["R2-NET-REL"]["nets"] == 0 and r["R2-NECK-REL"]["nets"] == 0


def test_neck_needs_wider_copper_at_two_ends(tmp_path):
    ref = designer(tmp_path)
    neck = ours(tmp_path, [("A", 0.5, "F.Cu", 0, 0, 5, 0), ("A", 0.4, "F.Cu", 5, 0, 6, 0), ("A", 0.4, "F.Cu", 6, 0, 7, 0),
                           ("A", 0.5, "F.Cu", 7, 0, 9, 0)])
    r = M.readings(neck, ref)
    assert r["R2-NET"] == {"nets": 1, "pieces": 2, "connections": 2} and r["R2-NECK"]["pieces"] == 2
    assert r["R2-NECK-REL"]["nets"] == 1 and r["R1-NET"]["nets"] == 0
    taper = ours(tmp_path, [("A", 0.5, "F.Cu", 0, 0, 5, 0), ("A", 0.4, "F.Cu", 5, 0, 6, 0)], name="t.kicad_pcb")
    r = M.readings(taper, ref)
    assert r["R2-NET"]["nets"] == 1 and r["R2-NECK"]["nets"] == 0
    other_layer = [("A", 0.5, "F.Cu", 0, 0, 5, 0), ("A", 0.4, "F.Cu", 5, 0, 6, 0), ("A", 0.5, "B.Cu", 6, 0, 9, 0)]
    assert M.readings(ours(tmp_path, other_layer, name="n.kicad_pcb"), ref)["R2-NECK"]["nets"] == 0
    assert M.readings(ours(tmp_path, other_layer, vias=[("A", 6, 0)], name="v.kicad_pcb"), ref)["R2-NECK"]["nets"] == 1


def test_rel_is_excused_only_by_the_designers_own_flag(tmp_path):
    ref = designer(tmp_path, [("SIG", 0.4, "F.Cu", 0, 0, 5, 0), ("SIG", 0.3, "F.Cu", 5, 0, 6, 0), ("SIG", 0.4, "F.Cu", 6, 0, 9, 0),
                              ("GND", 0.25, "F.Cu", 0, 1, 5, 1)])
    segs = [("A", 0.4, "F.Cu", 0, 0, 5, 0), ("A", 0.3, "F.Cu", 5, 0, 6, 0), ("A", 0.4, "F.Cu", 6, 0, 9, 0),
            ("B", 0.5, "F.Cu", 0, 1, 2, 1), ("B", 0.25, "F.Cu", 2, 1, 3, 1), ("B", 0.5, "F.Cu", 3, 1, 5, 1)]
    r = M.readings(ours(tmp_path, segs), ref)
    assert r["R2-NECK"]["nets"] == 2 and r["R2-NECK-REL"]["nets"] == 1
    assert r["R2-NET"]["nets"] == 2 and r["R2-NET-REL"]["nets"] == 1


def test_unjoined_nets_are_counted_with_a_reason_never_dropped(tmp_path):
    ref = designer(tmp_path)
    fps = [("R1", [("1", "A"), ("2", "A")]), ("X9", [("1", "N")]), ("R2", [("1", "D"), ("1", "E")]), ("", [("1", "F")])]
    b = ours(tmp_path, [("A", 0.1, "F.Cu", 0, 0, 5, 0), ("Z", 0.1, "F.Cu", 0, 3, 5, 3), ("", 0.1, "F.Cu", 0, 4, 5, 4)], fps=fps)
    joined, unjoined = M.join(b, ref)
    assert joined == {} and unjoined == {"A": "split", "N": "not_in_reference", "Z": "no_pad", "D": "no_pad", "E": "no_pad",
                                         "F": "no_pad"}
    r = M.readings(b, ref)
    assert b.ambiguous_keys == 1 and b.no_key_pads == 1
    assert r["unjoined"] == 6 and r["unjoined_with_pieces"] == 2 and r["R1-NET"]["nets"] == 0
    assert r["R1-BOARD"] == {"nets": 3, "pieces": 3, "connections": 1} and r["netless_pieces"] == 1
    assert {row[2] for row in r["_nets"] if row[0] == "Z"} == {"R1-BOARD", "unjoined:no_pad"}


def test_given_width_by_pattern_and_default(tmp_path):
    ref = designer(tmp_path)
    pro = tmp_path / "routed.kicad_pro"
    pro.write_text(json.dumps({"board": {"design_settings": {"rules": {"min_track_width": 0.15}}}, "net_settings": {
        "classes": [{"name": "Default", "track_width": 0.5}, {"name": "thin", "track_width": 0.2}],
        "netclass_patterns": [{"netclass": "thin", "pattern": "B"}], "netclass_assignments": None}}))
    g = M.load_given(pro)
    assert M.given_width(g, "B") == 0.2 and M.given_width(g, "A") == 0.5 and g["min_track_width"] == 0.15
    r = M.readings(ours(tmp_path, [("A", 0.5, "F.Cu", 0, 0, 5, 0)]), ref, g)
    assert r["GIVEN-WIDER"] == {"nets": 1, "connections": 2}       # A: 0.5 given, the designer drew 0.4
    assert r["GIVEN-NARROWER"] == {"nets": 2, "connections": 1}    # B: 0.2 under 0.25; C: Default 0.5 under 0.6
    assert r["OURS-WIDER"]["nets"] == 1 and r["stated_min_mm"] == 0.15
    assert M.load_given(tmp_path / "none.kicad_pro") is None and M.readings(ref, ref)["GIVEN-WIDER"] is None


def test_a_missing_board_is_a_named_status(tmp_path, monkeypatch):
    monkeypatch.setattr(M, "FIXTURES", tmp_path / "fixtures")
    assert M._one({"suite": "s", "board": "pcbench__b", "runs": []})["status"] == "no_reference"
    d = tmp_path / "fixtures" / "b"
    d.mkdir(parents=True)
    old(d, "raw.kicad_pcb", OLD_FPS, [("SIG", 0.4, "F.Cu", 0, 0, 5, 0)])
    routed = modern(tmp_path, "routed.kicad_pcb", FPS, [("A", 0.3, "F.Cu", 0, 0, 5, 0)])
    out = M._one({"suite": "s", "board": "pcbench__b", "runs": [("r1", str(routed), "0" * 64), ("r2", str(tmp_path / "no"), None)]})
    assert out["status"] == "ok" and out["runs"]["r2"] == {"status": "no_routed_file"}
    assert out["runs"]["r1"]["sha_ok"] is False and out["runs"]["r1"]["R1-NET"]["pieces"] == 1
    s = M.summarize([out], {"sources": [{"suite": "s", "run": "r1"}, {"suite": "s", "run": "r2"}]})
    assert s["s | r1"]["R1-NET"]["boards"] == 1 and s["s | r1"]["sha_not_equal"] == ["pcbench__b"]
    assert s["s | r2"]["counted"] == 0 and s["s | r2"]["not_counted"] == ["pcbench__b"]
    assert s["s | r1"]["R1-NET"]["mean_share_upper_bound"] == round(2 / 3, 6)
