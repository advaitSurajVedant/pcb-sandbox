"""E467 s1 table + planned mm. Run after scripts/e467_fit.py (/usr/bin/python3). Prints per-comp counts, writes s1_tab.json"""
import json, collections, importlib.util, sys
sys.path.insert(0, ".")
spec = importlib.util.spec_from_file_location("ap", "tools/autopsy.py"); ap = importlib.util.module_from_spec(spec); spec.loader.exec_module(ap)
R = "runs/eval/fr-keepout@v64-e14-c3/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/s0/"
INP = R + "input.kicad_pcb"; DES = "runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb"
d = json.load(open("runs/builder/e467/s1.json")); res = d["res"]
t = collections.defaultdict(lambda: collections.Counter())
for r in res:
    c = r.get("comp", "-")
    t[c]["ends"] += 1; t[c]["join_ok"] += r["ok"]
    t[c]["stub_hit"] += bool(r.get("stub_hits")); t[c]["via_hit"] += bool(r.get("via_hits")); t[c]["lane_hit"] += bool(r.get("lane_hits"))
    t[c]["rule_" + r["rule"]] += 1
for c, v in sorted(t.items()): print(c, dict(v))
SETS = [("J5", "RN5"), ("J6", "U2"), ("RN5", "U6"), ("J5", "U6"), ("U1", "U2")]
out = {}
for name, brd in (("e465", "runs/builder/e465/lay.kicad_pcb"), ("e467", "runs/builder/e467/s1_new.kicad_pcb")):
    r = ap.bundles_only(INP, brd, DES); seen = {}
    for x in r["list"]:
        k = (x["a"], x["b"])
        if k in SETS and k not in seen: seen[k] = (x["ours_mm"], x["designer_mm"])
    out[name] = dict(ours=round(sum(v[0] for v in seen.values()), 1), designer=round(sum(v[1] for v in seen.values()), 1),
                     per={"%s-%s" % k: v for k, v in seen.items()})
    print(name, out[name]["ours"], "of", out[name]["designer"])
json.dump(dict(tab={c: dict(v) for c, v in t.items()}, mm=out), open("runs/builder/e467/s1_tab.json", "w"), indent=1)
