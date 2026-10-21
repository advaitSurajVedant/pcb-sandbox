"""pcb-bcw0 step 1: run the finisher on the 4 targets' stored v34 600 s routes, in parallel; write step1.json.
    uv run python scripts/finisher_targets.py [--budget-s 240]"""
import argparse
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "runs/builder/pcb-n67j/out600_work"
OUT = ROOT / "runs/builder/pcb-bcw0/step1"
TARGETS = ["pcbench__mppt-2420-hc_mppt-2420-hc", "pcbench__pwm-2420-lus_pwm-2420-lus",
           "pcbench__kitspace_BalthazarKeyboard3-keycaps", "pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield"]


def one(b, budget):
    p = subprocess.run([sys.executable, "-m", "router.fr_keepout.finisher", str(SRC / b), str(OUT / b),
                        "--budget-s", str(budget)], capture_output=True, text=True, cwd=ROOT)
    f = OUT / b / "finisher.json"
    row = {"board": b, "rc": p.returncode}
    if f.exists():
        d = json.loads(f.read_text())
        row.update(opens_before=d["before"][1], opens_after=d["after"][1], errors_before=d["before"][2],
                   errors_after=d["after"][2], tried=d["tried"], added=d["added"], line=d["line"], s=d["s"])
    else:
        row["error"] = (p.stderr or p.stdout)[-300:]
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--budget-s", type=float, default=240.0)
    a = ap.parse_args()
    with ThreadPoolExecutor(4) as ex:
        rows = list(ex.map(lambda b: one(b, a.budget_s), TARGETS))
    (OUT.parent / "step1.json").write_text(json.dumps(rows, indent=1))
    print(json.dumps([{k: r.get(k) for k in ("board", "opens_before", "opens_after", "added")} for r in rows])[:900])


if __name__ == "__main__":
    main()
