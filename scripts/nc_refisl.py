"""pcb-6nsn item 2 worker, /usr/bin/python3 (pcbnew). Islands of the open nets in the stored reference routes
(human placement; runs/builder/pool-ref-route/<board>/<r>/wd/routed.kicad_pcb). Usage: nc_refisl.py <out.json>"""
import json
import sys
from pathlib import Path

import pcbnew

sys.path.insert(0, "/home/advait/pcb-sandbox/scripts")
R = Path("/home/advait/pcb-sandbox")
NETS = {}
for k in json.load(open(R / "runs/builder/near-clean/islands.json")):
    b, _, n = k.split("|")
    NETS.setdefault(b, set()).add(n)


def islands(b, net):
    conn = b.GetConnectivity()
    items = [p for p in b.GetPads() if p.GetNetname() == net] + [t for t in b.Tracks() if t.GetNetname() == net]
    seen, out = set(), []
    for s in items:
        if s.m_Uuid.AsString() in seen:
            continue
        st, pads = [s], []
        seen.add(s.m_Uuid.AsString())
        while st:
            it = st.pop()
            if it.Type() == pcbnew.PCB_PAD_T:
                pads.append("%s.%s" % (it.GetParentFootprint().GetReference(), it.GetNumber()))
            for n in list(conn.GetConnectedTracks(it)) + list(conn.GetConnectedPads(it)):
                kk = n.m_Uuid.AsString()
                if kk not in seen and n.GetNetname() == net:
                    seen.add(kk)
                    st.append(n)
        if pads:
            out.append(sorted(pads))
    return out


res = {}
for b, nets in NETS.items():
    if b.startswith("bee-light"):
        nets = set(nets) | {"LED_D2_4"}
    for r in ("r1", "r2"):
        f = R / ("runs/builder/pool-ref-route/%s/%s/wd/routed.kicad_pcb" % (b, r))
        if not f.exists():
            continue
        bd = pcbnew.LoadBoard(str(f))
        for n in sorted(nets):
            res["%s|%s|%s" % (b, r, n)] = islands(bd, n)
json.dump(res, open(sys.argv[1], "w"), indent=1)
for k, v in res.items():
    print(k[:70], len(v))
