"""Pick near-clean boards from a results.jsonl; write targets.tsv (pcb-4mam)."""
import json, sys, os
src = sys.argv[1]
out = sys.argv[2]
rows = [json.loads(l) for l in open(src)]
if len(sys.argv) > 3:
    print(sorted(rows[0]["tiers"].keys()))
    sys.exit()
recs = []
for r in rows:
    t = r.get("tiers", {})
    recs.append((r["board"], t.get("T0_integrity_ok"), t.get("T1_shorts"),
                 t.get("T2_legal_completion"), t.get("T3_drc_errors"),
                 t.get("clean_pass"), r["runtime_s"]))
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w") as f:
    f.write("board\tT0\tshorts\tT2\tT3\tclean\truntime_s\n")
    for x in sorted(recs, key=lambda x: (-(x[3] or 0))):
        f.write("\t".join(str(v) for v in x) + "\n")
print(len(recs))
