"""pcb-c6x step 2: pick the sample (seeded) -> runs/builder/c6x/sample_boards.txt (A14 B14 C14 D6, one board per repo)."""
import json
import random

R = [json.loads(ln) for ln in open("runs/builder/c6x/screen.jsonl")]
ok = [r for r in R if r["input_errors"] == 0 and r["nets"] >= 4 and r["area_cm2"] > 2]
rnd = random.Random(20261008)
rnd.shuffle(ok)
want = {"A": 14, "B": 14, "C": 14, "D": 6}
seen, out = set(), []
for r in ok:
    if want[r["tier"]] > 0 and r["author_repo"] not in seen:
        seen.add(r["author_repo"])
        want[r["tier"]] -= 1
        out.append(r["board"])
open("runs/builder/c6x/sample_boards.txt", "w").write("\n".join(out) + "\n")
print(len(out), want)
