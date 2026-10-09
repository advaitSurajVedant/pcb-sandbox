"""sample_boards.txt minus boards already in sample.jsonl -> todo.txt"""
import json
from pathlib import Path

d = Path("runs/builder/c6x")
done = set()
if (d / "sample.jsonl").exists():
    done = {json.loads(ln)["board"] for ln in (d / "sample.jsonl").read_text().splitlines() if ln.strip()}
todo = [b for b in (d / "sample_boards.txt").read_text().split() if b not in done]
(d / "todo.txt").write_text("\n".join(todo) + "\n")
print(len(todo))
