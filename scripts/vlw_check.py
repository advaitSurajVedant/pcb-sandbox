"""Summarize vlw-progress.jsonl: batch coverage, boards, reject reasons (one JSON line)."""
import collections
import json

rows = [json.loads(line) for line in open("runs/tmp/vlw-progress.jsonl")]
done = set(r["repo"].split(":")[-1].replace("/", "__") for r in rows)
want = [x for line in open("runs/tmp/batches.txt") for x in line.strip().split(",")]
print(json.dumps({
    "wanted": len(want), "done": len(done),
    "missing": [w for w in want if w not in done],
    "boards": sum(r["got"] for r in rows),
    "t3only": sum(r.get("t3only", 0) for r in rows),
    "why": collections.Counter(r.get("why", "scored") for r in rows),
}))
