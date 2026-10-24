"""/usr/bin/python3 scripts/e068_zones.py : zones on the 3 starters (informational)"""
import sys
import pcbnew
for bd in ["nunchuk_rf_hw_NunchukRF_V3", "ponchoeduciaaiot_ponchoeduciaaiot", "pwm-2420-lus_pwm-2420-lus"]:
    b = pcbnew.LoadBoard(f"/home/advait/pcb-data/pcbench/{bd}/unrouted.kicad_pcb")
    bb = b.GetBoardEdgesBoundingBox()
    print(bd, "board mm", bb.GetWidth() / 1e6, bb.GetHeight() / 1e6, "layers", b.GetCopperLayerCount())
    for z in b.Zones():
        zb = z.GetBoundingBox()
        print("  zone", z.GetNetname(), [b.GetLayerName(l) for l in z.GetLayerSet().Seq()], "keepout" if z.GetIsRuleArea() else "",
              round(zb.GetWidth() / 1e6, 1), round(zb.GetHeight() / 1e6, 1))
