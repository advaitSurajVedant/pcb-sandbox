"""pcb-fpxu: 11-board fast loop (6 targets + 5 clean), A = v25 alone vs B = v25 + fixed lanes, 300 s each.
usage: fpxu_batch.py [out.jsonl]   (run through tools/gpu-run; plan stages use /usr/bin/python3 for pcbnew)
Each row keeps A and B: fr_final, reroute tail, fallback 'after' triple (the post-legalize open count is the
second number of that triple; compare A and B on it, not on fr_final)."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "runs/builder/pcb-fpxu/fast/rows.jsonl"
out.parent.mkdir(parents=True, exist_ok=True)
T = ROOT / "scripts/lanes_trial.py"
rows = json.loads((ROOT / "runs/builder/pcb-fpxu/step5/corridors.json").read_text())
done = set()
if out.exists():
    done = {json.loads(ln)["board"] for ln in out.read_text().splitlines()}


def run(py, *a):
    return subprocess.run([py, str(T), *a], capture_output=True, text=True, cwd=ROOT)


def brief(x):
    fb = x.get("fallback")
    after = fb.get("after") if isinstance(fb, dict) else str(fb)[-120:]
    return {"fr_final": x.get("fr_final"), "fallback_after": after, "output": x.get("output")}


for r in rows:
    b = r["board"]
    if b in done:
        continue
    row = {"board": b, "role": r["role"]}
    for mode in ("strip", "plan", "add"):
        p = run("/usr/bin/python3", mode, b)
        if p.returncode:
            row["error"] = mode + ": " + p.stderr[-200:]
            break
        if mode == "plan":
            row["plan"] = json.loads(p.stdout.strip().splitlines()[-1])
    if "error" not in row:
        p = run(sys.executable, "route", b, "300", "AB")
        res = ROOT / "runs/builder/pcb-fpxu/step5b" / b / "result_AB.json"
        if res.exists():
            d = json.loads(res.read_text())
            for k in "AB":
                row[k] = brief(d.get(k, {}))
        else:
            row["error"] = "route: " + p.stderr[-200:]
    with open(out, "a") as f:
        f.write(json.dumps(row, default=str) + "\n")
