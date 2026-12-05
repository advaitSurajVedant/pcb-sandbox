import pcbnew, sys
A = 'runs/eval/fr-keepout@v72-e14-q1/dev-v2-rs2/pcbench__nunchuk_rf_hw_NunchukRF_V3/s0/routed.kicad_pcb'
B = 'runs/eval/fr-keepout@v73-e14-q1/dev-v2-rs2/pcbench__nunchuk_rf_hw_NunchukRF_V3/s0/routed.kicad_pcb'
CLR = int(0.15 * 1e6)
a = pcbnew.LoadBoard(A)
b = pcbnew.LoadBoard(B)


def items(bd):
    out = [(t, t.GetNetname()) for t in bd.GetTracks()]
    for fp in bd.GetFootprints():
        for p in fp.Pads():
            out.append((p, p.GetNetname()))
    return out


bi = items(b)
for net in ('NRF_MOSI', 'BOOT0', 'NRF_CE', 'CHUK_P1_C', 'RX_BOOT'):
    mine = [t for t, n in items(a) if n == net and t.GetClass() in ('PCB_TRACK', 'PCB_VIA', 'PCB_ARC')]
    hits = {}
    for t in mine:
        lays = [l for l in t.GetLayerSet().Seq() if l in (pcbnew.F_Cu, pcbnew.B_Cu)]
        for o, on in bi:
            if on == net:
                continue
            for l in lays:
                if not o.IsOnLayer(l):
                    continue
                s1 = t.GetEffectiveShape(l)
                s2 = o.GetEffectiveShape(l)
                if s1.Collide(s2, CLR):
                    hits.setdefault(on, 0)
                    hits[on] += 1
                    break
    print(net, len(mine), 'items; collide with', hits)
