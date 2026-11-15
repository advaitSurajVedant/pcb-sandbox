"""E554 s1: per violation pair of drc_<tag>.json: widths, layers, nets, distance from U1, centre gap. usage: e554_pairs.py <s0 dir> <tag>"""
import collections
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import geom, sexpr  # noqa: E402

D = pathlib.Path(sys.argv[1])
tag = sys.argv[2]
t = sexpr.parse_file(D / "stages/01-import.kicad_pcb")
nm = geom.netmap(t)
seg = {}
for c in t:
    if sexpr.head(c) == "segment":
        u = geom.uuid_of(c)
        w = sexpr.find(c, "width")
        n = sexpr.find(c, "net")
        seg[u] = (float(w[1]), str(sexpr.find(c, "layer")[1]), nm.get(n[1]) if n else None, geom.xy(c, "start"), geom.xy(c, "end"))
inp = sexpr.parse_file(D / "input.kicad_pcb")
inu = {geom.uuid_of(c) for c in inp if sexpr.head(c) == "segment"}
o = json.load(open(ROOT / f"runs/builder/e554/drc_{tag}.json"))
rows = []
cnt = collections.Counter()
for x in o:
    if x["type"] not in ("clearance", "shorting_items"):
        continue
    a = [seg.get(u) for u in x["uuid"]]
    if None in a:
        cnt["missing"] += 1
        continue
    ins = [u in inu for u in x["uuid"]]
    key = (x["type"], tuple(sorted(round(s[0], 3) for s in a)), tuple(ins))
    cnt[key] += 1
    rows.append({"type": x["type"], "act": x["act"], "w": [s[0] for s in a], "layer": [s[1] for s in a],
                 "net": [s[2] for s in a], "input": ins, "pos": x["pos"]})
json.dump(rows, open(ROOT / f"runs/builder/e554/pairs_{tag}.json", "w"), indent=1)
for k, v in cnt.most_common(14):
    print(v, k)
