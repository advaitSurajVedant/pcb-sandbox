"""pcb-c6x step 3: pick 36 more from pool.jsonl (dup==0): all C, 12 B, 16 A; one board per repo -> todo.txt"""
import json
import random

P = [json.loads(x) for x in open("runs/builder/c6x/pool.jsonl")]
ok = [p for p in P if "err" not in p and p["dup"] == 0]
rnd = random.Random(20261008)
rnd.shuffle(ok)
want = {"A": 16, "B": 12, "C": 8}
seen, out = set(), []
for p in ok:
    if want[p["tier"]] > 0 and p["author_repo"] not in seen:
        seen.add(p["author_repo"])
        want[p["tier"]] -= 1
        out.append(p["board"])
open("runs/builder/c6x/todo.txt", "w").write("\n".join(out) + "\n")
print(len(out), want)
