import json, sys, re, collections
sys.path.insert(0, '.')
d = json.load(open('runs/builder/e509_bundles.json'))
for b, L in d.items():
    L.sort(key=lambda x: -(x["designer_mm"] or 0))
    for x in L[:3]:
        print(b[:8], x["wires"], round(x["designer_mm"]), round(x["ours_mm"] or 0), x["ours_vias"], x["designer_vias"], x["a"], x["b"], str(x["nets"])[:90])
