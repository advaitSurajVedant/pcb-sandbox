"""E285 label job: run scripts/e285_label.py on designers' boards (train+val of runs/builder/e076/splits.json that have a
fixture and an unrouted board; never dev-v2, test or holdout boards; karabas-nano and srambo are excluded here, their labels come
from E284). Skips boards that already have a label file; errors are recorded in the label file, never stop the job.
usage: e285_launch.py [--jobs 8] [--limit N] [--dry]
Launch: tools/gpu-run e285 uv run python router/e285_launch.py --jobs 8
Output: runs/builder/e285/labels/<board>.json, runs/builder/e285/labels_summary.json"""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs/builder/e285"
a = sys.argv
jobs = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 8
limit = int(a[a.index("--limit") + 1]) if "--limit" in a else 0
HELD = {"karabas-nano_karabas-nano-revB", "srambo_1_srambo_1"}
sp = json.load(open(ROOT / "runs/builder/e076/splits.json"))
names = [n for k in ("train", "val") for n in sp[k] if n not in HELD and (ROOT / "runs/fixtures" / n / "raw.kicad_pcb").exists()
         and (Path.home() / "pcb-data/pcbench" / n / "unrouted.kicad_pcb").exists()]
todo = [n for n in names if not (OUT / "labels" / (n + ".json")).exists()]
if limit:
    todo = todo[:limit]
print("boards", len(names), "todo", len(todo), flush=True)
if "--dry" in a:
    sys.exit(0)


def one(n):
    try:
        subprocess.run(["uv", "run", "python", "scripts/e285_label.py", n], cwd=ROOT, timeout=1500, capture_output=True)
    except Exception as e:
        (OUT / "labels").mkdir(parents=True, exist_ok=True)
        (OUT / "labels" / (n + ".json")).write_text(json.dumps({"board": n, "error": "timeout/launch " + str(e)[:100]}))


with ThreadPoolExecutor(jobs) as ex:
    list(ex.map(one, todo))
rows = []
for f in sorted((OUT / "labels").glob("*.json")):
    j = json.loads(f.read_text())
    b = j.get("bundles", [])
    rows.append({"board": j["board"], "bundles": len(b), "lanes": sum(1 for x in b if x["lanes"]), "marked": sum(x["marked"] for x in b),
                 "off_s": j.get("off_s"), "error": j.get("error")})
(OUT / "labels_summary.json").write_text(json.dumps(rows))
print("done", len(rows), "errors", sum(1 for r in rows if r["error"]), "with bundles", sum(1 for r in rows if r["bundles"]))
