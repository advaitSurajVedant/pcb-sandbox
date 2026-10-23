"""pcb-oz62 1c: rerun fallback + dangling clean-up (v40 setting) from the stored Freerouting result in 3 separate
processes with PYTHONHASHSEED 1..3, pinned to CPUs 0-7,16-23; then judge each by kicad-cli drc. Prints <=10 lines."""
import json, os, subprocess, sys, time, collections
from pathlib import Path
cpus = set(range(0, 8)) | set(range(16, 24))
os.sched_setaffinity(0, cpus)
procs = []
for s in (1, 2, 3):
    env = dict(os.environ, PYTHONHASHSEED=str(s))
    t = time.time()
    p = subprocess.Popen(["uv", "run", "python", "scripts/fr_post_one.py", "v38", "h%d" % s], env=env)
    procs.append((s, p, t))
res = {}
for s, p, t in procs:
    p.wait()
    wall = round(time.time() - t)
    D = Path("runs/builder/fr-keepout-v43/rerun/v38-h%d" % s)
    out = D / "routed.kicad_pcb"
    t1 = time.time()
    subprocess.run(["tools/kicad-cli", "pcb", "drc", "--format", "json", "--severity-all", "--all-track-errors",
                    "-o", str(D / "drc.json"), str(out)], capture_output=True)
    d = json.load(open(D / "drc.json"))
    v = collections.Counter(x["type"] for x in d["violations"])
    res[s] = {"run_s": wall, "check_s": round(time.time() - t1, 1), "unconn": len(d.get("unconnected_items", [])),
              "track_dangling": v.get("track_dangling", 0)}
    print(s, res[s], flush=True)
json.dump(res, open("runs/builder/fr-keepout-v43/rerun/summary.json", "w"))
