import json
from pathlib import Path
R = Path("runs/builder/e223")
out = ["# E223 step 3: ribbon path on the routed board with a crossing cost (informational)",
       "Cost: 6 path-cost units per 0.25 mm cell on another net's track (about 10 cells = 15 mm of detour per crossed track); other nets' vias hard; cap --max-cut 8; Freerouting max(120 s, 15 s per ripped net); accept rule unchanged.", ""]
for name, dirs in (("karabas-nano", ["s3k_a", "s3k_b", "s3k_c", "s3k_d"]), ("P8000", ["s3p_a", "s3p_b", "s3p_c"])):
    out += ["## " + name, "| bundle | wires | laid free | nets crossed (would cut) | laid | FR s | opens before -> core -> FR | accepted | mm before -> after |", "|---|---|---|---|---|---|---|---|---|"]
    acc = 0
    seen = {}
    for d in dirs:
        f = R / d / "bundles.jsonl"
        if not f.exists():
            continue
        for l in f.read_text().splitlines():
            r = json.loads(l)
            seen[r["bundle"]] = r
    for k in sorted(seen):
        r = seen[k]
        acc += bool(r["accepted"])
        out.append("| %d %s-%s | %d | %s | %s%s | %s | %s | %s -> %s -> %s | %s | %s -> %s |" % (
            k, *(r.get("ends") or ["?", "?"]), r["wires"], r.get("laid_free"), r.get("room_would_cut"), " over cap" if r.get("why") == "over cap" else "",
            r.get("laid"), r.get("fr_s", "-"), r["opens_before"], r.get("opens_after_core"), r.get("opens_after"), "yes" if r["accepted"] else "no", r.get("mm_before"), r.get("mm_after")))
    out.append("accepted: %d of %d" % (acc, len(seen)))
    out.append("")
Path(R / "step3_table.md").write_text("\n".join(out))
print(len(out))
