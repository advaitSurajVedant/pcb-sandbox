"""Cluster table2.jsonl (pcb-2zca) and print the counts used in the note. Writes clusters.json. Informational."""
import collections as C
import json
import pathlib

OUT = pathlib.Path(__file__).resolve().parents[1] / "runs/builder/fr-illegal"
rows = [json.loads(x) for x in (OUT / "table2.jsonl").read_text().splitlines() if x]
w = json.loads((OUT / "witness.json").read_text())
rows = [r for r in rows if r["witness"] == "ok"]


def cl(r):
    t = r["type"]
    ks = [(r[k] or {}).get("kind") for k in "AB"]
    if t == "copper_edge_clearance":
        return "EDGE"
    if t in ("hole_clearance", "hole_to_hole") or "drill" in t:
        return "HOLE"
    if "zone" in ks:
        return "ZONE"
    if t == "solder_mask_bridge":
        return "MASK"
    if t in ("track_width", "via_diameter", "annular_width"):
        return "WIDTH"
    if "pad" in ks and set(ks) <= {"pad", "track", "via"}:
        return "PAD"
    if set(ks) <= {"track", "via"}:
        return "TRK"
    return "OTHER"


for r in rows:
    r["cl"] = cl(r)
print("rows", len(rows), "witness total", sum(v["got"] for v in w.values() if v["witness"] == "ok"))
tot = C.Counter((r["side"], r["cl"]) for r in rows)
print({f"{s}:{c}": n for (s, c), n in sorted(tot.items())})
print(dict(C.Counter((r["cl"], r["type"]) for r in rows)))
pb = C.defaultdict(C.Counter)
for r in rows:
    pb[r["board"]][(r["side"], r["cl"])] += 1
both = [b for b in pb if any(k[0] == "H" for k in pb[b]) and any(k[0] == "P" for k in pb[b])]
res = {}
for c in sorted({r["cl"] for r in rows}):
    h = {b: pb[b].get(("H", c), 0) for b in both}
    p = {b: pb[b].get(("P", c), 0) for b in both}
    res[c] = {"H": sum(h.values()), "P": sum(p.values()),
              "P>=1.5H": sum(1 for b in both if p[b] >= 1.5 * h[b] and p[b] > 0),
              "H>=1.5P": sum(1 for b in both if h[b] >= 1.5 * p[b] and h[b] > 0)}
print("boards with both sides", len(both))
for c, v in res.items():
    print(c, v)
(OUT / "clusters.json").write_text(json.dumps({"counts": res, "per_board": {
    b: {f"{s}:{c}": n for (s, c), n in v.items()} for b, v in pb.items()}}, indent=1))
for b in sorted(pb):
    print(b[:26], {f"{s}{c}": n for (s, c), n in sorted(pb[b].items())})
