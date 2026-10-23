"""For each open pad: pad pos/size/layers, nearest same-net track endpoints and vias, other-net copper within 1mm."""
import sys, math, pcbnew
ROOT = "/home/advait/pcb-sandbox/runs/eval/fr-keepout@v40-e11-r%d/dev-v2-rs2/pcbench__%s/s0/routed.kicad_pcb"
CASES = [("ponchoeduciaaiot_ponchoeduciaaiot", "U6", "24"), ("nunchuk_rf_hw_NunchukRF_V3", "U1", "44"),
         ("nunchuk_rf_hw_NunchukRF_V3", "U2", "6"), ("pwm-2420-lus_pwm-2420-lus", "U1", "8"),
         ("pwm-2420-lus_pwm-2420-lus", "U1", "24"), ("kitspace_BalthazarKeyboard3-keycaps", "U1", "29"),
         ("kitspace_BalthazarKeyboard3-keycaps", "U1", "39"),
         ("Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4", "U501", "10")]
mm = pcbnew.ToMM
for b, ref, num in CASES:
    bd = pcbnew.LoadBoard(ROOT % (1, b))
    p = bd.FindFootprintByReference(ref).FindPadByNumber(num)
    pos = p.GetPosition(); net = p.GetNetname(); sz = p.GetSize()
    print(f"## {b[:16]} {ref}.{num} net={net} at ({mm(pos.x):.3f},{mm(pos.y):.3f}) size {mm(sz.x):.2f}x{mm(sz.y):.2f} layer={bd.GetLayerName(p.GetLayer())} thru={p.HasHole()}")
    near = []
    for t in bd.GetTracks():
        isv = t.Type() == pcbnew.PCB_VIA_T
        pts = [t.GetPosition()] if isv else [t.GetStart(), t.GetEnd()]
        for q in pts:
            d = math.hypot(q.x - pos.x, q.y - pos.y)
            if d < pcbnew.FromMM(2.0):
                near.append((mm(d), t.GetNetname() == net, "via" if isv else bd.GetLayerName(t.GetLayer()), mm(t.GetWidth()), (mm(q.x), mm(q.y))))
    for n in sorted(near)[:8]:
        print("   d=%.3f same=%s %s w=%.3f at (%.3f,%.3f)" % (n[0], n[1], n[2], n[3], *n[4]))
