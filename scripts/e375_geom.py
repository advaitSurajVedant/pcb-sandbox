import pcbnew, sys, math
b = pcbnew.LoadBoard('runs/builder/e375/p_13_base/input.kicad_pcb')
mm = lambda v: round(v / 1e6, 2)
for ref in ('D10', 'D9'):
    f = b.FindFootprintByReference(ref)
    print(ref, f.GetValue(), mm(f.GetPosition().x), mm(f.GetPosition().y), f.GetOrientationDegrees(), len(list(f.Pads())))
    for p in list(f.Pads())[:30]:
        s = p.GetSize()
        print(' ', p.GetNumber(), mm(p.GetPosition().x), mm(p.GetPosition().y), mm(s.x), mm(s.y), p.GetNetname(), p.IsOnLayer(pcbnew.B_Cu), p.IsOnLayer(pcbnew.F_Cu))
