"""Builds scripts/e467_fan.py from e467_fit.py (whole-bundle fan variant). Run: python3 scripts/e467_mkfan.py"""
s = open("scripts/e467_fit.py").read()
a = s.index("    # order along the cross axis at the hop")
b = s.index("    TL = 1.5")
new = '''    # E467 s2: whole-bundle fan. Pads of the comp's group in row order; each lane leaves its pad straight along the row
    # normal; vias in two staggered rows at distance HOP and HOP+STG, lateral position = the pad's own.
    cx, cy = FPC[comp]
    pcs = [a["pc"] for a in g]
    mx = sum(p[0] for p in pcs) / len(pcs); my = sum(p[1] for p in pcs) / len(pcs)
    vx, vy = mx - cx, my - cy
    if abs(vx) >= abs(vy): nxv, nyv = (1 if vx >= 0 else -1), 0
    else: nxv, nyv = 0, (1 if vy >= 0 else -1)
    along = 1 if nyv == 0 else 0
    g.sort(key=lambda a: a["pc"][along])
    for i, a in enumerate(g):
        d = HOP + (i % 2) * STG
        a["shift"] = 0.0
        a["via"] = (a["pc"][0] + nxv * d, a["pc"][1] + nyv * d)
'''
s = s[:a] + new + s[b:]
s = s.replace("WP = float(sys.argv[3]) if len(sys.argv) > 3 else 0.8",
              "WP = float(sys.argv[3]) if len(sys.argv) > 3 else 0.8\nSTG = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0")
s = s.replace('w1 = wp(a["comp"], a["pc"], a["via"]); a["w1"] = w1\n    newsegs.append((a["net"], "F.Cu", a["pc"], w1)); newsegs.append((a["net"], "F.Cu", w1, a["via"]))',
              'w1 = a["pc"]; a["w1"] = w1\n    newsegs.append((a["net"], "F.Cu", a["pc"], a["via"]))')
s = s.replace('pieces.append(("F.Cu", a["pc"], a["w1"])); pieces.append(("F.Cu", a["w1"], a["via"]));',
              'pieces.append(("F.Cu", a["pc"], a["via"]));')
s = s.replace('OUT + "s1.json"', 'OUT + "s2.json"').replace('OUT + "s1_new.kicad_pcb"', 'OUT + "s2_new.kicad_pcb"')
open("scripts/e467_fan.py", "w").write(s)
