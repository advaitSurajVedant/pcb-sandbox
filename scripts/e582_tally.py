import json
r = json.load(open("runs/e582/gaps.json"))
by = {}
for x in r:
    by.setdefault(x["net"], []).append(x)
opens = len(r) // 2
tight = sum(any(e.get("tight") for e in v) for v in by.values())
u1 = sum(any(e.get("ref") == "U1" for e in v) for v in by.values())
gaps = sorted({(e["ref"], e["gap"]) for e in r if e.get("ref") in ("U1", "C2", "U2")})
print(json.dumps({"opens": opens, "nets": len(by), "open_with_tight_end": tight, "nets_with_U1_end": u1, "gaps": gaps[:8]}))
