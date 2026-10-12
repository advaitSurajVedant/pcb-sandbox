from pathlib import Path
p = Path("tests/test_grid_rules.py")
s = p.read_text()
i = s.index("def test_stock_command_unchanged")
s = s[:i] + '''def test_h4_drill_vs_track_skipped_only_when_covered():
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
    assert cand["version"] == 23
    assert cand["command"][-2:] == ["--mask-clearance", "--grid-rules"]
    out = subprocess.run(["git", "diff", "--stat", "--", "router/search", "eval"], cwd=ROOT, capture_output=True, text=True).stdout
    assert out.strip() == ""
'''
p.write_text(s)
