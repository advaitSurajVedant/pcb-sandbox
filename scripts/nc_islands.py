"""pcb-6nsn worker, runs under /usr/bin/python3 (pcbnew 9.0.8). Usage: nc_islands.py <out.json>
For the 7 near-clean boards and both Referee runs: per open net, the copper islands (pads + tracks + vias, BFS over
GetConnectedTracks/GetConnectedPads) in the last Freerouting session's board (fr-work/p2-out-0.kicad_pcb) and in the
final routed board. Reads only; routes nothing."""
import json
import sys
from pathlib import Path

import pcbnew

R = Path("/home/advait/pcb-sandbox")
BOARDS = ["DasBlinkinput_Das_Blinkinput", "NavigationThing_NavigationThing", "ThinkerShield_ThinkerShield",
          "bee-light-measurement-matrix_bee-light-measurement-matrix", "clock_cb2",
          "fan_controller_fan_controller", "shutter_Shutter_V4"]


def islands(b, net):
    conn = b.GetConnectivity()
    pads = [p for p in b.GetPads() if p.GetNetname() == net]
    trk = [t for t in b.Tracks() if t.GetNetname() == net]
    seen = set()
    out = []
    for start in pads + trk:
        k = start.m_Uuid.AsString()
        if k in seen:
            continue
        stack, comp = [start], {"pads": [], "trk": 0}
        seen.add(k)
        while stack:
            it = stack.pop()
            if it.Type() == pcbnew.PCB_PAD_T:
                comp["pads"].append("%s.%s" % (it.GetParentFootprint().GetReference(), it.GetNumber()))
            else:
                comp["trk"] += 1
            nb = list(conn.GetConnectedTracks(it)) + list(conn.GetConnectedPads(it))
            for n in nb:
                kk = n.m_Uuid.AsString()
                if kk not in seen and n.GetNetname() == net:
                    seen.add(kk)
                    stack.append(n)
        out.append(comp)
    return out


def main():
    res = {}
    for b in BOARDS:
        for r in ("r1", "r2"):
            d = R / ("runs/eval/placement-v4-place-v2-e7-%s/place-v2/%s" % (r, b))
            drc = json.load(open(d / "routed_drc.json"))
            nets = set()
            for u in drc["unconnected_items"]:
                for i in u["items"]:
                    nets.add(i["description"].split("[")[1].split("]")[0])
            for tag, f in (("fr", d / "fr-work/p2-out-0.kicad_pcb"), ("routed", d / "routed.kicad_pcb")):
                bd = pcbnew.LoadBoard(str(f))
                for n in sorted(nets):
                    isl = islands(bd, n)
                    res.setdefault("%s|%s|%s" % (b, r, n), {})[tag] = [
                        {"pads": sorted(c["pads"]), "trk": c["trk"]} for c in isl if c["pads"]]
    json.dump(res, open(sys.argv[1], "w"), indent=1)
    for k, v in res.items():
        print(k[:60], "fr", len(v["fr"]), "routed", len(v["routed"]))


main()
