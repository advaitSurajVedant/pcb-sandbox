import json, hashlib
from pathlib import Path
R = Path("runs/e608")
rec = {}
for l in open("runs/e599/rows.jsonl"):
    r = json.loads(l)
    if r.get("layout_sha"): rec[r["board"]] = r["layout_sha"]
plan = {}
for l in open(R/"plan.jsonl"):
    r = json.loads(l); plan[r["board"]] = r["record_clean3"]
out = ["| board | ours | record | verdict |", "|---|---|---|---|"]
diff = 0
for b, clean in plan.items():
    if not clean: continue
    p = R/"pick"/b/"r0"/"placed.kicad_pcb"
    if not p.is_file():
        out.append(f"| {b} | - | {rec.get(b)} | PENDING |"); continue
    s = hashlib.sha1(p.read_bytes()).hexdigest()[:12]
    v = "EQUAL" if s == rec.get(b) else "DIFF"
    diff += v == "DIFF"
    out.append(f"| {b} | {s} | {rec.get(b)} | {v} |")
(R/"sha_check.md").write_text("\n".join(out)+"\n")
print(len(out)-2, "clean boards; DIFF", diff)
