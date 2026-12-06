"""E584 step3: designer-board P0 failures by kind (from reasons text; ref prefix decides kind)."""
import json, re, collections
d = json.load(open("runs/e582/p0_designer_all.json"))


def kind(ref):
    r = re.sub(r"[^A-Za-z]+.*", "", ref).upper()
    if r in ("FID", "MK", "LOGO", "G", "REF", "LOGO", "SYM"):
        return "mark"
    if r in ("H", "MH", "HOLE", "MTG"):
        return "hole"
    if r in ("J", "P", "CN", "CON", "USB", "X", "SW", "BT", "BAT", "JP", "TP"):
        return "conn"
    return "part"


pair = re.compile(r"(?:Footprint |^)([A-Za-z0-9_.\-]+)(?: overlaps | / Footprint )([A-Za-z0-9_.\-]+)")
out, tot = {}, collections.Counter()
for b, v in d.items():
    c = collections.Counter()
    pairs = []
    for r in v["reasons"]:
        if r.startswith("placed board differs"):
            continue
        if "outside" in r:
            c["outside"] += 1
            tot["outside"] += 1
            continue
        m = pair.search(r)
        if not m:
            c["other"] += 1
            tot["other"] += 1
            continue
        a, bb = m.group(1), m.group(2)
        ks = sorted([kind(a), kind(bb)])
        k = "+".join(ks)
        if ks == ["part", "part"]:
            k = "real-real"
        c[k] += 1
        tot[k] += 1
        pairs.append((a, bb))
    if c:
        out[b] = {"counts": dict(c), "pairs": pairs[:200]}
json.dump(out, open("runs/e584/p0_kinds.json", "w"))
print(len(out), "boards with real reasons;", dict(tot))
for b, v in sorted(out.items()):
    print(b[:28], v["counts"])
