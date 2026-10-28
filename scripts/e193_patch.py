from pathlib import Path
p = Path("router/fr_keepout/gridroute.py")
s = p.read_text()


def rep(a, b, n=-1):
    global s
    assert a in s, a
    s = s.replace(a, b, n)


rep("holes.append((pd.GetPosition().x, pd.GetPosition().y, max(dz.x, dz.y) / 2, pd.GetNetCode()))",
    "holes.append((pd.GetPosition().x, pd.GetPosition().y, max(dz.x, dz.y) / 2, pd.GetNetCode(),\n"
    "                              max(hclr, pd.GetLocalClearance() or 0) if PADCLR else hclr))")
rep("holes.append((tr.GetPosition().x, tr.GetPosition().y, tr.GetDrillValue() / 2, tr.GetNetCode()))",
    "holes.append((tr.GetPosition().x, tr.GetPosition().y, tr.GetDrillValue() / 2, tr.GetNetCode(), hclr))")
rep("for hx, hy, hr, hn in holes:", "for hx, hy, hr, hn, hcl in holes:")
rep("(hr + hclr + w / 2 + slack) / pitch)", "(hr + hcl + w / 2 + slack) / pitch)")
rep("_stamp(vblk, cx_, cy_, (hr + hclr + via_dr / 2 + slack) / pitch)", "_stamp(vblk, cx_, cy_, (hr + hcl + via_dr / 2 + slack) / pitch)")
rep("GRIDX = set()", "PADCLR = False  # E193: a pad's own (local) clearance also widens its hole clearance; argument `grid-padclr`\nGRIDX = set()", 1)
rep('    legal = "grid-legal" in sys.argv[10:]', '    global PADCLR\n    PADCLR = "grid-padclr" in sys.argv[10:]\n    legal = "grid-legal" in sys.argv[10:]', 1)
p.write_text(s)
