"""E556: classify Aleste import conflicts by type, other item kind, gap."""
import collections, json, re
d = json.load(open("runs/builder/e554/drc_aleste.json"))
def kind(s):
    s = s or ""
    for k in ("Track", "Via", "PTH pad", "SMD pad", "NPTH", "Zone", "Pad"):
        if s.startswith(k): return k
    return s.split()[0] if s else "?"
def fam(s):
    m = re.search(r" of (\w+)", s or ""); return m.group(1) if m else ""
rows = []
for x in d:
    if x["type"] not in ("clearance", "shorting_items", "hole_clearance"): continue
    a = re.search(r"clearance ([\d.]+) mm; actual ([\d.]+)", x["desc"])
    req, act = (a.group(1), a.group(2)) if a else (None, None)
    h = re.search(r"min ([\d.]+) ?mm.*actual ([\d.]+)", x["desc"])
    if h and not a: req, act = h.group(1), h.group(2)
    ks = sorted(kind(i) for i in x["items"])
    rows.append((x["type"], "+".join(ks), req, act, x["items"], x["pos"][0] if x["pos"] else None))
c = collections.Counter((r[0], r[1]) for r in rows)
print(len(rows), c.most_common(10))
c2 = collections.Counter((r[0], r[1], r[2], r[3]) for r in rows)
print(c2.most_common(12))
json.dump(rows, open("runs/builder/e556/rows.json", "w"), default=str)
