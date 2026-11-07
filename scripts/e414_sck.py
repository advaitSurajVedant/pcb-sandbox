"""E414 s2 extra: NRF_SCK alone, lift ALL other nets; then drop nets back one at a time (greedy) to find the minimal lift set.
usage: python3 scripts/e414_sck.py <wi> -> runs/builder/e414/sck_w<wi>.json"""
import json, sys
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


def ok(s, tag):
    dst, n = g["make"](tag, set(s))
    return g["lay_alone"](dst, key)[key]["found"], n


res = {"nets": allnets}
f, n = ok(allnets, "sckall")
res["all_laid"] = f
print("all", f, len(allnets), flush=True)
keep = list(allnets)
if f:
    for nm in list(allnets):
        t = [x for x in keep if x != nm]
        f2, n2 = ok(t, "sckg")
        if f2:
            keep = t
    res["minimal"] = keep
    res["lifted_items"] = ok(keep, "sckmin")[1]
    # radius with minimal set
    a, b, _ = [x for x in [[o["a"], o["b"], o["net"]] for o in r0["list"] if g["keyof"](o) == key]][0]
    rr = {}
    for r in (2, 5, 10, None):
        dst, n = g["make"]("sckr", set(keep), (a, b), r)
        rr[str(r)] = [n, g["lay_alone"](dst, key)[key]["found"]]
        print(r, rr[str(r)], flush=True)
        if rr[str(r)][1]:
            break
    res["radius"] = rr
print(json.dumps(res)[:600])
json.dump(res, open(g["D"] / ("sck_w%s.json" % wi), "w"), indent=1)
