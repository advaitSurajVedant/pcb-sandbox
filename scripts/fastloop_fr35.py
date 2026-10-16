"""fast loop with the REGISTERED command of fr-keepout (router/candidates/fr-keepout.json).
usage: uv run python scripts/fastloop_fr.py TAG [--minus SWITCH] BOARD[:N] ...   (N routes, default 1; seed 0)
rows -> runs/builder/fr-keepout-v31/fixed/<TAG>.jsonl ; prints one line per route."""
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
sys.path.insert(0, ".")
from eval import metrics  # noqa: E402

args = sys.argv[1:]
tag = args.pop(0)
minus = []
while args and args[0] == "--minus":
    args.pop(0)
    minus.append(args.pop(0))
plus = []
while args and args[0] == "--plus":
    args.pop(0)
    plus.append(args.pop(0))
reg = json.load(open("router/candidates/fr-keepout.json"))
cases = Path("runs/builder/pcb-ykr5/step1/cases")
root = Path("runs/builder/fr-keepout-v35/fixed")
root.mkdir(parents=True, exist_ok=True)
jobs = []
for a in args:
    b, _, n = a.partition(":")
    b = next(x.name for x in sorted(cases.iterdir()) if b in x.name)
    for k in range(int(n or 1)):
        jobs.append((b, k))


def one(job):
    b, k = job
    src = cases / b / "input.kicad_pcb"
    d = root / tag / b / f"r{k}"
    d.mkdir(parents=True, exist_ok=True)
    out = d / "routed.kicad_pcb"
    fill = {"{input}": str(src), "{output}": str(out), "{budget_s}": "300", "{seed}": "0"}
    argv = [fill.get(x, x) for x in reg["command"]]
    argv += plus
    if minus:
        argv = [x for x in argv if x not in minus]
    t0 = time.time()
    p = subprocess.run(argv, capture_output=True, text=True, cwd=".")
    (d / "log.txt").write_text((p.stdout or "")[-4000:] + (p.stderr or "")[-4000:])
    for ext in (".kicad_pro", ".kicad_dru"):
        if not out.with_suffix(ext).exists() and src.with_suffix(ext).exists():
            out.with_suffix(ext).write_bytes(src.with_suffix(ext).read_bytes())
    row = {"board": b, "route": k, "minus": minus, "argv": argv[5:], "rc": p.returncode, "wall": round(time.time() - t0)}
    try:
        t = metrics.tiers(src, out, reference=None)
        rj = t["detail"].get("required_joins") or {}
        row.update(open=rj.get("suite_nets", 0) - rj.get("made", 0), errors=t["T3_drc_errors"],
                   clean=t["clean_pass"])
    except Exception as e:
        row["err"] = str(e)[:200]
    txt = (p.stdout or "") + (p.stderr or "")
    row["mask_floor_seen"] = "mask_clearance_floor_mm" in txt
    row["ripup_lines"] = [ln for ln in txt.splitlines() if "ripup" in ln.lower() or "rip-up" in ln.lower()][-3:]
    with open(root / f"{tag}.jsonl", "a") as f:
        f.write(json.dumps(row) + "\n")
    print(json.dumps({k2: row[k2] for k2 in row if k2 != "ripup_lines"}), flush=True)


with ThreadPoolExecutor(8) as ex:
    list(ex.map(one, jobs))
