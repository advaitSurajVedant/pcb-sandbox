"""E408 step 2 launcher (informational): v63 route (router.fr_keepout) + stored plans in data/trunks-e408 (PCB_E329=1):
the v61 bus plans plus the joint plan of the open connections on P8000 and PSLab. 4 boards in parallel at 6x the required
budget (min 600 s, as e403_run).
usage: uv run python router/e408_run.py [--out runs/builder/e408/run] [--boards p8000,pslab,control,hex]
Per board <out>/<board>/: arm.json, routed.kicad_pcb, log.json, err.log, run.json, autopsy.json, bundles.txt, stages/."""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "runs/structure-freeze/dev-v2-rs2"
BOARDS = {"p8000": "pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator", "pslab": "pcbench__kitspace_PSLab",
          "control": "pcbench__kitspace_Control_20Board", "hex": "pcbench__4_digit_hex_display_4_digit_display"}
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
ARM_KEYS = ("PCB_STAGES", "PCB_E190", "PCB_WITH_RULES", "PCB_E329", "E329_PLAN_DIR")


def one(name, out):
    full = BOARDS[name]
    out.mkdir(parents=True, exist_ok=True)
    for e in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        if (R / full / ("input" + e)).exists():
            shutil.copy(R / full / ("input" + e), out / ("input" + e))
    inp = out / "input.kicad_pcb"
    env = dict(os.environ, PCB_STAGES="1", PCB_E190="1", PCB_WITH_RULES="1", PCB_E329="1", E329_PLAN_DIR=str(ROOT / "data/trunks-e408"))
    for k in ("E322_TRUNKS", "PCB_E369_K", "PCB_E383"):
        env.pop(k, None)
    (out / "arm.json").write_text(json.dumps({"board": name, "arm_env": {k: env[k] for k in ARM_KEYS}}))
    sys.path.insert(0, str(ROOT))
    from eval import budget as B
    bud = str(int(min(14400.0, max(600.0, 6.0 * B.for_board("dev-v2-rs2", full)["required"]))))
    cmd = ["uv", "run", "python", "-m", "router.fr_keepout", str(inp), str(out / "routed.kicad_pcb"), bud, "0"] + FLAGS
    t0 = time.time()
    with open(out / "log.json", "w") as lo, open(out / "err.log", "w") as er:
        p = subprocess.run(cmd, cwd=ROOT, env=env, stdout=lo, stderr=er)
    res = {"rc": p.returncode, "seconds": round(time.time() - t0), "budget": bud}
    if (out / "routed.kicad_pcb").exists():
        r = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "board", str(out / "routed.kicad_pcb"), "--input", str(inp)],
                           cwd=ROOT, capture_output=True, text=True)
        (out / "autopsy.json").write_text(r.stdout)
        raw = ROOT / "runs/suites/dev-v2" / full / "reference.kicad_pcb"
        c = ["uv", "run", "python", "tools/autopsy.py", "bundles", str(inp), "--routed", str(out / "routed.kicad_pcb")]
        if raw.exists():
            c += ["--designer", str(raw)]
        r = subprocess.run(c, cwd=ROOT, capture_output=True, text=True)
        (out / "bundles.txt").write_text(r.stdout)
    (out / "run.json").write_text(json.dumps(res))
    print(json.dumps({name: res}), flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default="runs/builder/e408/run")
    ap.add_argument("--boards", default="p8000,pslab,control,hex")
    ap.add_argument("--one", default=None)
    a = ap.parse_args()
    out = Path(a.out) if Path(a.out).is_absolute() else ROOT / a.out
    if a.one:
        return one(a.one, out / a.one)
    ps = [subprocess.Popen(["uv", "run", "python", str(Path(__file__)), "--one", b, "--out", str(out)], cwd=ROOT)
          for b in a.boards.split(",")]
    for p in ps:
        p.wait()


if __name__ == "__main__":
    main()
