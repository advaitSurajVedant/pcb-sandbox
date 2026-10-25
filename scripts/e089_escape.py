"""E089 step 4: of the pads of connections lost at the fan-out, how many have a designer track of the same net
touching the pad centre (an escape stub)? /usr/bin/python3 scripts/e089_escape.py -> runs/builder/e089/escape.json"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import pcbnew  # noqa: E402

from router import e077_ceiling as E  # noqa: E402

out = {}
for b in ("bobc_matrix_clock", "clock_cb2", "kitspace_120-channel-test-board"):
    res = json.load(open(ROOT / "runs/builder/e089" / (b + ".json")))
    segs = E.segs_of(pcbnew.LoadBoard(str(E.FIX / b / "raw.kicad_pcb")))
    ends = {}
    for s in segs:
        for p in ((s[2], s[3]), (s[4], s[5])):
            ends.setdefault(s[0], []).append((p, s[1]))
    pads = tot = hit = 0
    for a, c, net in res["fanout_pads"]:
        for q in (a, c):
            pads += 1
            if any(math.dist(q, p) < 0.1 for p, _ in ends.get(net, [])):
                hit += 1
    out[b] = dict(fanout_conns=len(res["fanout_pads"]), pads=pads, pads_with_designer_stub=hit)
(ROOT / "runs/builder/e089/escape.json").write_text(json.dumps(out))
print(out)
