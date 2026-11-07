"""E418 (a): NRF_SCK minimal lift set by greedy drop in reverse-alphabetical and one seeded random order.
usage: e418_sck.py <wi> -> runs/builder/e418/sck_w<wi>.json"""
import json, sys, random
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
wi = sys.argv[1]
src = (ROOT / "scripts/e414_pairs.py").read_text().split('out = {"sq"')[0]
g = {"__name__": "x", "__file__": str(ROOT / "scripts/e414_pairs.py")}
sys.argv = ["x", wi]
exec(src, g)
bd = g["pcbnew"].LoadBoard(str(g["BASE"]))
allnets = sorted({t.GetNetname() for t in bd.GetTracks()} - g["NETS"])
r0 = g["A"].autopsy(str(g["BASE"]), str(g["inp"]))
key = [g["keyof"](o) for o in r0["list"] if o["net"] == "NRF_SCK"][0]


def ok(s):
    dst, n = g["make"]("e418sck", set(s))
    return g["lay_alone"](dst, key)[key]["found"]


res = {}
for name, order in (("reverse", sorted(allnets, reverse=True)),
                    ("random", random.Random(418).sample(allnets, len(allnets)))):
    keep = list(allnets)
    if not ok(keep):
        res[name] = None
        continue
    for nm in order:
        t = [x for x in keep if x != nm]
        if ok(t):
            keep = t
    res[name] = keep
    print(wi, name, keep, flush=True)
json.dump(res, open(ROOT / "runs/builder/e418" / ("sck_w%s.json" % wi), "w"), indent=1)
