"""/usr/bin/python3 scripts/e068_reach.py : reach of each open on v40 r1 boards at v40 width vs board min width (informational)"""
import glob
import sys
import pcbnew
sys.path.insert(0, ".")
from router.bundle_finish import blocked
from router.bundle_finish.finish import drc, opens, _ends
BO = ["nunchuk_rf_hw_NunchukRF_V3", "ponchoeduciaaiot_ponchoeduciaaiot", "pwm-2420-lus_pwm-2420-lus"]
orig = blocked._pitch
lines = []
for bd in BO:
    R = glob.glob(f"runs/eval/fr-keepout@v40-e11-r1/dev-v2-rs2/pcbench__{bd}/s0/routed.kicad_pcb")[0]
    b = pcbnew.LoadBoard(R)
    ds = b.GetDesignSettings()
    nets = ds.m_NetSettings
    cls = {k: (v.GetTrackWidth() / 1e6, v.GetClearance() / 1e6) for k, v in nets.GetNetclasses().items()}
    cls["Default"] = (nets.GetDefaultNetclass().GetTrackWidth() / 1e6, nets.GetDefaultNetclass().GetClearance() / 1e6)
    lines.append(f"{bd}: classes {cls} min_track {ds.m_TrackMinWidth/1e6} min_clr {ds.m_MinClearance/1e6}")
    op = opens(drc(R))
    res = {}
    for tag in ("v40", "min"):
        blocked._pitch = orig if tag == "v40" else (lambda bb: (ds.m_TrackMinWidth / 1e6, orig(bb)[1]))
        m = blocked.Model(R)
        for n, (net, ia, ib) in enumerate(op):
            pa, pb = _ends(b, ia, ib)
            if not pa or not pb:
                res[(n, tag)] = "noend"
                continue
            r = m.solve(net, pa[:2], pb[:2], la=pa[2], lb=pb[2])
            res[(n, tag)] = r["reach"] + (f"/{r.get('n_bundles')}b" if r["reach"] == "bundle" else "")
    for n, (net, ia, ib) in enumerate(op):
        lines.append(f"  {net} {ia['description'][:40]} | {ib['description'][:40]}: w={res[(n,'v40')]} minw={res[(n,'min')]}")
open("runs/builder/e068/reach.txt", "w").write("\n".join(lines) + "\n")
print("\n".join(l[:230] for l in lines))
