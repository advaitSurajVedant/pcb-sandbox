"""E295 s3: run the legalize DRC on stage 02 of E291 srambo; for each lane net, which violations name its deleted copper?"""
import json, re, shutil, sys
from pathlib import Path
from collections import Counter
sys.path.insert(0, ".")
from eval import drc, geom, metrics, sexpr

R = Path("runs/builder/e291/full/srambo/all")
W = Path("runs/builder/e295/why")
W.mkdir(parents=True, exist_ok=True)
b02 = W / "02.kicad_pcb"
shutil.copy(R / "stages/02-import.kicad_pcb", b02)
inp = R / "input.kicad_pcb"
for e in (".kicad_pro", ".kicad_dru"):
    if (R / ("input" + e)).exists():
        shutil.copy(R / ("input" + e), W / ("02" + e))
r = drc.run(b02, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
tree = sexpr.parse_file(b02)
base = {u for c in geom.copper(sexpr.parse_file(inp)) if (u := geom.uuid_of(c))}
routed = {u for c in geom.copper(tree) if (u := geom.uuid_of(c))} - base
names = dict(re.findall(r'\(net (\d+) "([^"]*)"\)', b02.read_text()))
netof = {}
for c in geom.copper(tree):
    n = sexpr.find(c, "net")
    if n and geom.uuid_of(c):
        netof[geom.uuid_of(c)] = names.get(str(n[1]), "?")
unc = set()
for it in json.load(open("runs/builder/e294/drc08.json"))["unconnected_items"]:
    for i in it["items"]:
        m = re.search(r"\[([^\]]+)\]", i["description"])
        if m:
            unc.add(m.group(1))
lanes = json.load(open(R / "fr-work/lanes.json"))
lanenets = {l["net"] for l in lanes}
cnt = Counter()
per = {}
for v in r["report"].get("violations") or []:
    its = v.get("items") or []
    hit = [i["uuid"] for i in its if i.get("uuid") in routed]
    for u in hit:
        n = netof.get(u)
        if n in lanenets:
            other = [netof.get(i["uuid"], "input") for i in its if i["uuid"] != u]
            cnt[(v["type"], n in unc)] += 1
            per.setdefault(n, []).append((v["type"], other[:2]))
print(r["errors"], dict(cnt))
Path("runs/builder/e295/why.json").write_text(json.dumps({n: per[n][:6] for n in per}, indent=0))
