import json
import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, "router")
from router.e599_pipeline_launch import record_layout, moved, sha as fsha  # noqa: E402

R = Path("runs/e608")
sha = {}
for line in open("runs/e599/rows.jsonl"):
    r = json.loads(line)
    if r.get("layout_sha"):
        sha[r["board"]] = r["layout_sha"]
plan = {}
for line in open(R / "plan.jsonl"):
    r = json.loads(line)
    plan[r["board"]] = r["record_clean3"]
out = ["| board | moved | first 5 | record sha | verdict |", "|---|---|---|---|---|"]
same = mv = pend = 0
for b, clean in plan.items():
    if not clean:
        continue
    try:
        sha[b] = fsha(record_layout(b))
    except OSError:
        sha[b] = None
    p = R / "pick" / b / "r0" / "placed.kicad_pcb"
    if not p.is_file():
        pend += 1
        out.append("| %s | - | - | %s | PENDING |" % (b, sha.get(b)))
        continue
    m = moved(record_layout(b), p)
    if m:
        mv += 1
    else:
        same += 1
    out.append("| %s | %d | %s | %s | %s |" % (b, len(m), " ".join(m[:5]), sha.get(b), "MOVED" if m else "SAME"))
(R / "pose_check.md").write_text("\n".join(out) + "\n")
print("SAME %d, MOVED %d, PENDING %d" % (same, mv, pend))
