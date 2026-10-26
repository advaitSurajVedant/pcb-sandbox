"""E126 step 3 (live): grouped_vias finisher ('alone' arm) with plain vs learned via spots on stored Router v40 boards.
usage: uv run python scripts/e126_live.py run <short> <plain|learned> [budget_s=400]   |   sum
Outputs runs/builder/e126/<short>_<arm>.kicad_pcb/.json ; sum writes runs/builder/e126/live.json."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
OUT = ROOT / "runs/builder/e126"
BASE = ROOT / "runs/eval/fr-keepout@v40-e11-r2/dev-v2-rs2"
AUT = ROOT / "runs/autopsy/fr-keepout@v40-e11-r2/dev-v2-rs2"
NAMES = {"PSLab": "pcbench__kitspace_PSLab", "karabas-nano": "pcbench__karabas-nano_karabas-nano-revB",
         "120ch": "pcbench__kitspace_120-channel-test-board"}


def run(short, arm, budget):
    from router.finish import grouped_vias as G
    OUT.mkdir(parents=True, exist_ok=True)
    d = BASE / NAMES[short] / "s0"
    out = OUT / f"{short}_{arm}.kicad_pcb"
    st = G.run(str(d / "routed.kicad_pcb"), str(d / "input.kicad_pcb"), str(out), "alone",
               str(AUT / (NAMES[short] + ".json")), budget, "plain", print, via_spots=arm)
    (OUT / f"{short}_{arm}.json").write_text(json.dumps(st))
    print(json.dumps(st)[:600])


def autopsy_of(board, inp):
    p = subprocess.run([sys.executable, "tools/autopsy.py", "board", str(board), "--input", str(inp)], cwd=ROOT,
                       capture_output=True, text=True)
    return p.stdout


def partial(board, inp):
    p = subprocess.run([sys.executable, "tools/autopsy.py", "partial", str(board), "--input", str(inp)], cwd=ROOT,
                       capture_output=True, text=True)
    try:
        return json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:  # noqa: BLE001
        return {"err": (p.stdout + p.stderr)[-200:]}


def summ():
    res = {}
    for short, name in NAMES.items():
        inp = BASE / name / "s0" / "input.kicad_pcb"
        row = {"v40": partial(BASE / name / "s0" / "routed.kicad_pcb", inp)}
        for arm in ("plain", "learned"):
            f = OUT / f"{short}_{arm}.kicad_pcb"
            if f.exists():
                row[arm] = {"stats": json.load(open(OUT / f"{short}_{arm}.json")), "partial": partial(f, inp)}
        res[short] = row
    (OUT / "live.json").write_text(json.dumps(res, indent=1))
    for k, r in res.items():
        print(k, {a: (v.get("partial", v).get("done"), v.get("partial", v).get("score")) for a, v in r.items()})


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(sys.argv[2], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else 400.0)
    else:
        summ()
