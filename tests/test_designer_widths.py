"""pcb-5fjr: scripts/designer_widths.py fires c1_net, n2 and c3 once each on made-up boards, none on a control."""
import sys

sys.path.insert(0, "scripts")
sys.path.insert(0, ".")

import designer_widths as dw  # noqa: E402
from eval import sexpr as sx  # noqa: E402


def seg(w, net):
    return f"(segment (start 0 0) (end 1 0) (width {w}) (layer F.Cu) (net {net}))"


def board(version_line, segs):
    nets = '(net 0 "") (net 1 "A") (net 2 "B") (net 3 "C")'
    return f"(kicad_pcb {version_line} (setup (trace_min 0.15)) {nets} {' '.join(segs)})"


def hist(tmp_path, name, text):
    p = tmp_path / name
    p.write_text(text)
    return dw.width_hist(sx.parse_file(p))


def test_each_condition_fires_once_and_control_is_silent(tmp_path):
    # designer: KiCad 4 style. A at 0.2, B at 0.25 (one width), C at 0.2
    des = hist(tmp_path, "d.kicad_pcb", board("(version 4) (host pcbnew 4.0.4-stable)", [seg(0.2, 1), seg(0.25, 2), seg(0.2, 3)]))
    # ours: current style. A at 0.15 (narrower: c1), B at 0.25 and 0.3 (two widths: n2), C at 0.2 (router was given 0.3: c3)
    ours = hist(tmp_path, "o.kicad_pcb", board("(version 20241229) (generator pcbnew)", [seg(0.15, 1), seg(0.25, 2), seg(0.3, 2), seg(0.2, 3)]))
    r = dw.compare(des, ours, {"A": 0.15, "B": 0.25, "C": 0.3}, {"C": 2})
    assert (r["c1_net"], r["n2"], r["c3"], r["open3"]) == (1, 1, 1, 2)
    assert r["c1_board"] == 1  # only A's segment is under the designer's board minimum 0.2
    assert r["joined"] == 3 and r["unjoined"] == 0


def test_control_fires_nothing(tmp_path):
    des = hist(tmp_path, "d.kicad_pcb", board("(version 4)", [seg(0.2, 1), seg(0.25, 2), seg(0.2, 3)]))
    ours = hist(tmp_path, "o.kicad_pcb", board("(version 20241229)", [seg(0.2, 1), seg(0.25, 2), seg(0.2, 3)]))
    r = dw.compare(des, ours, {"A": 0.2, "B": 0.25, "C": 0.2}, {"C": 2})
    assert (r["c1_net"], r["c1_board"], r["n2"], r["c3"], r["open3"]) == (0, 0, 0, 0, 0)


def test_unjoined_is_counted(tmp_path):
    des = hist(tmp_path, "d.kicad_pcb", board("(version 4)", [seg(0.2, 1)]))
    ours = hist(tmp_path, "o.kicad_pcb", board("(version 20241229)", [seg(0.2, 2)]))
    r = dw.compare(des, ours, {}, {})
    assert r["joined"] == 0 and r["unjoined"] == 2
