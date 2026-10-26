"""E115: run one arm of the corridor-guided rip-up on Router v40's stored board.
usage (system python): e115_run.py <short> <arm> <budget_s>
Writes runs/builder/e115/<arm>/<short>.kicad_pcb, .events.json, .json"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, ROOT)
for k in ("BUNDLE_REFILL", "BUNDLE_HOLES", "BUNDLE_SMOOTH_VIAS", "BUNDLE_VIAS", "BUNDLE_NOCUT"):   # E101/E109 legal-copper switches
    os.environ[k] = "1"
NAMES = {"PSLab": "kitspace_PSLab", "karabas-nano": "karabas-nano_karabas-nano-revB", "P8000": "P8000_WDC_Emulator_P8000_WDC_Emulator"}


def partial(board, inp):
    r = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "partial", str(board), "--input", inp],
                       capture_output=True, text=True, timeout=900)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:  # noqa: BLE001
        return None


if __name__ == "__main__":
    short, arm, budget = sys.argv[1], sys.argv[2], float(sys.argv[3])
    if len(sys.argv) > 4 and sys.argv[4] == "tb":
        os.environ["E115_TB"] = "1"
    from router.bundle_finish.corridor_rip import corridor_rip
    d = "runs/eval/fr-keepout@v40-e11-r2/dev-v2-rs2/pcbench__%s/s0/" % NAMES[short]
    o = "runs/builder/e115/%s/" % arm
    os.makedirs(o, exist_ok=True)
    ev = []
    res = corridor_rip(d + "routed.kicad_pcb", o + short + ".kicad_pcb", arm, "runs/builder/e115/%s.npz" % short,
                       budget, ev.append, partial, d + "input.kicad_pcb")
    json.dump(ev, open(o + short + ".events.json", "w"), indent=0)
    json.dump(res, open(o + short + ".json", "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "moves"}))
