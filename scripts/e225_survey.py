"""E225 step 1: which dev-v2 boards v40 (e14-c2) finishes clean, with designer bundles and mm.
usage: e225_survey.py   -> runs/builder/e225/survey.json (one entry per clean board)"""
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EV = ROOT / "runs/eval/fr-keepout@v40-e14-c2/dev-v2-rs2"
SF = ROOT / "runs/structure-freeze/dev-v2-rs2"
OUT = ROOT / "runs/builder/e225"
OUT.mkdir(parents=True, exist_ok=True)
rows = json.load(open(EV / "summary.json"))["rows"]
print(json.dumps(rows[0]["tiers"])[:600])


def one(r):
    b = r["board"]
    d = OUT / "survey" / b
    d.mkdir(parents=True, exist_ok=True)
    p = subprocess.run(["python3", "tools/autopsy.py", "bundles", str(SF / b / "input.kicad_pcb"), "--routed",
                        str(EV / b / "s0/routed.kicad_pcb"), "--designer", str(ROOT / "runs/fixtures" / b[9:] / "raw.kicad_pcb"),
                        "--json", str(d / "bundles.json")], cwd=ROOT, capture_output=True, text=True, timeout=500)
    return b, p.returncode, p.stdout[-300:]


with ThreadPoolExecutor(6) as ex:
    res = list(ex.map(one, rows))
print(sum(1 for x in res if x[1] == 0), "ok of", len(res))
print(res[0][2])
