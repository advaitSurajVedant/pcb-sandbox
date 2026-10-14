"""pcb-mh3e: --grid-rules switch (default off) of the fr_keepout fallback grid."""
import ast
import math
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GR = ROOT / "router/fr_keepout/gridroute.py"
FB = ROOT / "router/fr_keepout/fallback.py"
MN = ROOT / "router/fr_keepout/__main__.py"


def test_switch_default_off_and_no_env():
    src = GR.read_text()
    assert "GRIDX = set()" in src
    assert "os.environ" not in src and "import os" not in src
    assert "GRID_RULES = False" in FB.read_text()
    assert '"--grid-rules"' in MN.read_text()


def test_command_line_switch_absent_is_nine_arguments():
    src = FB.read_text()
    assert '(["grid-rules"] if GRID_RULES else [])' in src and "+ grid_extra_args()" in src
    # the 9 base arguments: script + src dst net ua ub min_w clr edge cap
    i = src.index("subprocess.run([")
    assert src[i:i + 400].count("str(") >= 5


def test_arc_chords_follow_arc_closely():
    src = GR.read_text()
    tree = ast.parse(src)
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_arc_chords")
    code = ast.get_source_segment(src, fn)
    MM = 1_000_000

    class V:
        def __init__(s, x, y):
            s.x, s.y = int(x), int(y)

    ns = dict(math=math, MM=MM, _V=V)
    exec(code, ns)  # noqa: S102

    class D:
        def GetStart(s):
            return V(10 * MM, 0)

        def GetArcMid(s):
            return V(0, 10 * MM)

        def GetEnd(s):
            return V(-10 * MM, 0)

    ch = ns["_arc_chords"](D())
    assert len(ch) > 2
    for a, b in ch:
        mx, my = (a.x + b.x) / 2, (a.y + b.y) / 2
        assert abs(math.hypot(mx, my) - 10 * MM) <= 0.011 * MM


def test_h4_drill_vs_track_skipped_only_when_covered():
    """pcb-no12: the via-drill-to-track capsule is skipped only on a routed layer and only when the copper rule's
    radius (c + via_d/2) is at least its own (hclr + via_dr/2); it cost +5 s of deadline per grid call on pwm-2420-lus."""
    src = GR.read_text()
    assert "if c + via_d / 2 >= hclr + via_dr / 2 and it.GetLayer() in lidx:" in src
    i = src.index("if c + via_d / 2 >= hclr + via_dr / 2")
    assert "continue" in src[i:i + 140]
    assert "_capsule(vblk, s.x, s.y, en.x, en.y, ox, oy, pitch, it.GetWidth() / 2 + hclr + via_dr / 2 + slack)" in src[i:i + 500]


def test_v23_command_is_v22_plus_grid_rules_and_pin_untouched():
    import json
    cand = json.loads((ROOT / "router/candidates/fr-keepout.json").read_text())
    # v24 (pcb-rk3p) replaced v23's registration: the pin's command + --grid-net-width, not v23's flags
    # v25 (pcb-qckl) adds --reroute-net-width after it
    assert cand["version"] == 25
    assert cand["command"][-2:] == ["--grid-net-width", "--reroute-net-width"]
    assert "--grid-rules" not in cand["command"]
    out = subprocess.run(["git", "diff", "--stat", "--", "router/search", "eval"], cwd=ROOT, capture_output=True, text=True).stdout
    assert out.strip() == ""
