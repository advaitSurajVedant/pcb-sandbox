import sys, math, pcbnew
d = "runs/builder/bundle-core/step7/pcbench__ThinkerShield_ThinkerShield/"
px, py = 213.075, 106.2
for f in ("core_stage", "out"):
    b = pcbnew.LoadBoard(d + f + ".kicad_pcb")
    rows = []
    for t in b.GetTracks():
        s, e = t.GetStart(), t.GetEnd()
        ds = min(math.dist((s.x/1e6, s.y/1e6), (px, py)), math.dist((e.x/1e6, e.y/1e6), (px, py)))
        if ds < 3.5:
            rows.append((t.GetNetname(), t.GetLayerName(), round(s.x/1e6,2), round(s.y/1e6,2), round(e.x/1e6,2), round(e.y/1e6,2), t.GetWidth()/1e6))
    print(f, len(rows))
    for r in rows[:14]: print(" ", r)
