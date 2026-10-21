"""pcb-bcw0 step 4 PART 2: finisher with bundle moves on the 4 targets' stored v34 600 s routes (parallel, CPUs 0-7,16-23).
    python3 scripts/bcw0_step3b.py [--budget-s 150]  -> runs/builder/pcb-bcw0/step3.json (per board rows)"""
import argparse
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "runs/builder/pcb-n67j/out600_work"
OUT = ROOT / "runs/builder/pcb-bcw0/step4"
TARGETS = ["pcbench__mppt-2420-hc_mppt-2420-hc", "pcbench__pwm-2420-lus_pwm-2420-lus",
           "pcbench__kitspace_BalthazarKeyboard3-keycaps", "pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield"]


def one(b, budget):
    p = subprocess.run(["taskset", "-c", "0-7,16-23", sys.executable, "-m", "router.fr_keepout.finisher",
                        str(SRC / b), str(OUT / b), "--budget-s", str(budget), "--moves", "--open-first"],
                       capture_output=True, text=True, cwd=ROOT)
    f = OUT / b / "finisher.json"
    row = {"board": b, "rc": p.returncode}
    if f.exists():
        d = json.loads(f.read_text())
        br, wr = d.get("bundle_ripup") or {}, d.get("wire_ripup") or {}
        row.update(opens_before=d["before"][1], opens_after_paths=(d.get("before_moves") or [0, 0])[1],
                   opens_after=d["after"][1], errors_before=d["before"][2], errors_after=d["after"][2],
                   bundle_attempts=len(br.get("attempts", [])), bundle_kept=d.get("bundle_kept"),
                   bundle_attempt_detail=br.get("attempts", []), bundle_skipped=br.get("skipped"),
                   wire_attempts=len(wr.get("attempts", [])), wire_kept=d.get("wire_kept"),
                   error=d.get("bundle_error"), line=d["line"], s=d["s"])
    else:
        row["error"] = (p.stderr or p.stdout)[-300:]
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--budget-s", type=float, default=150.0)
    a = ap.parse_args()
    with ThreadPoolExecutor(4) as ex:
        rows = list(ex.map(lambda b: one(b, a.budget_s), TARGETS))
    (OUT.parent / "step4_run.json").write_text(json.dumps(rows, indent=1, default=str))
    for r in rows:
        print(r["board"][9:22], r.get("opens_before"), r.get("opens_after_paths"), r.get("opens_after"),
              "bk", r.get("bundle_kept"), "wk", r.get("wire_kept"), r.get("s"), r.get("error"))


if __name__ == "__main__":
    main()
