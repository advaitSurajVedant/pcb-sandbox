"""E247 clash table. usage: e247_clash.py DE|S  (reads trace.json 'literal', plan.json; writes runs/builder/e247/clash_<arm>.json)"""
import collections
import json
import math
import sys
from pathlib import Path

import pcbnew

arm = sys.argv[1]
d = Path("runs/builder/e246/%s1" % arm)
tr = json.load(open(d / "trace.json"))["literal"]
plan = json.load(open(d / "plan/plan.json"))["bundles"]
b = pcbnew.LoadBoard(str(d / "plain_input.kicad_pcb"))
code2name = {n.GetNetCode(): n.GetNetname() for n in b.GetNetInfo().NetsByNetcode().values()}
net2bd = {}
for k, w in enumerate(plan):
    for nm in w["nets"]:
        net2bd[nm] = k


def dseg(p, a, c):
    dx, dy = c[0] - a[0], c[1] - a[1]
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


rows, cnt = [], collections.Counter()
for x in tr:
    for f in x["fails"]:
        if len(f) < 3:
            continue
        r = f[2]
        if not r.startswith("wire"):
            cnt[r.split("@")[0].split(" ")[0]] += 1
            continue
        _, onet, olay, xy, sz = r.split("|")
        onet = int(onet)
        hx, hy = map(float, xy.split(","))
        sw, sh = map(float, sz.split("x"))
        nm = code2name.get(onet, "?")
        kind = "via" if max(sw, sh) < 0.95 and abs(sw - sh) < 0.05 else ("pin/input" if nm not in net2bd else "track")
        if nm not in net2bd:
            kind = "input-board copper"
        else:
            bd = plan[net2bd[nm]]
            dp = bd["dpts"]
            dm = min(dseg((hx, hy), dp[i][:2], dp[i + 1][:2]) for i in range(len(dp) - 1))
            kind = ("via of plan" if max(sw, sh) < 0.95 else "track of plan") + (" bus%s" % bd["bundle"])
        key = "own bus" if nm in net2bd and plan[net2bd[nm]]["bundle"] == x["bundle"] and x["bundle"] is not None else kind
        cnt[key] += 1
        rows.append([x["net"], x["bundle"], nm, olay, hx, hy, kind])
Path("runs/builder/e247").mkdir(parents=True, exist_ok=True)
json.dump(dict(counts=cnt, rows=rows), open("runs/builder/e247/clash_%s.json" % arm, "w"), indent=0)
print(arm, dict(cnt))
