"""E558: classify import-stage DRC breaks (srambo v Aleste) by type, object pair, overlap, PTH pad rate."""
import collections, json, re, sys
def kind(s):
    for k in ("Track", "Via", "PTH pad", "SMD pad", "NPTH", "Zone", "Pad"):
        if s.startswith(k): return k
    return s.split()[0]
out = {}
for name in ("srambo", "aleste"):
    d = json.load(open(f"runs/builder/e558/drc_{name}.json"))["violations"]
    rows = [x for x in d if x["type"] in ("clearance", "shorting_items", "hole_clearance")]
    pair = collections.Counter(); ov = 0; pthhit = set(); typ = collections.Counter()
    for x in rows:
        ks = "+".join(sorted(kind(i["description"]) for i in x["items"]))
        typ[x["type"]] += 1; pair[(x["type"], ks)] += 1
        a = re.search(r"actual ([\d.]+)", x["description"])
        if x["type"] == "shorting_items" or (a and float(a.group(1)) == 0.0): ov += 1
        for i in x["items"]:
            if i["description"].startswith("PTH pad"): pthhit.add(i["uuid"])
    allt = collections.Counter(x["type"] for x in d)
    out[name] = dict(n=len(rows), types=dict(typ), pairs={f"{k[0]}|{k[1]}": v for k, v in pair.most_common(12)},
                     overlap0=ov, pth_pads_hit=len(pthhit), all_types=dict(allt.most_common(8)))
    print(name, json.dumps(out[name])[:1500])
json.dump(out, open("runs/builder/e558/classes.json", "w"), indent=1)
