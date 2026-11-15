"""E547: counts copper in boards (tracks, vias, locked tracks); optionally limited to a net list file (nets.json).
usage: /usr/bin/python3 scripts/e547_surv.py <board> [<board> ...]   (nets from runs/builder/e547/nets.json)
Prints one JSON line per board."""
import json, sys
from pathlib import Path
import pcbnew
NETS = set(json.load(open(Path(__file__).resolve().parent.parent / "runs/builder/e547/nets.json"))["nets"])
for f in sys.argv[1:]:
    b = pcbnew.LoadBoard(f)
    t = v = lt = 0
    for x in b.GetTracks():
        if x.GetNetname() not in NETS:
            continue
        if x.Type() == pcbnew.PCB_VIA_T:
            v += 1
        else:
            t += 1
            lt += x.IsLocked()
    print(json.dumps(dict(board=f[-60:], tracks=t, vias=v, locked_tracks=lt)))
