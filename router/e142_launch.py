"""E142 launcher: every dev-v2 board with 1+ enforced nets, at its e13 budget, PCB_LAYER_PLAN=1, PCB_STAGES=1, v40's flags.
usage: e142_launch.py [parallel=2]. Out: runs/e142/<board id>/routed.kicad_pcb (+stages/, log.json). Baseline: Referee's
runs/autopsy/fr-keepout@v40-e13-c1/dev-v2-rs2/ (not rerun). Boards and their enforced counts: scripts/e142_table.py."""
import json, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from eval import budget
BOARDS = ["Aleste-520EX_aleste", "P8000_WDC_Emulator_P8000_WDC_Emulator", "karabas-nano_karabas-nano-revB",
          "kitspace_BalthazarKeyboard3-keycaps", "nunchuk_rf_hw_NunchukRF_V3"]
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
env = dict(os.environ, PCB_LAYER_PLAN="1", PCB_STAGES="1")


def run(name):
    bid = "pcbench__" + name
    b = budget.for_board("dev-v2-rs2", bid)["route_s"]
    w = root / "runs/e142" / bid
    w.mkdir(parents=True, exist_ok=True)
    src = Path.home() / "pcb-data/pcbench" / name
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        if (src / ("unrouted" + ext)).exists():
            shutil.copyfile(src / ("unrouted" + ext), w / ("input" + ext))
    with open(w / "log.json", "w") as lo, open(w / "err.log", "w") as er:
        r = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(w / "input.kicad_pcb"),
                            str(w / "routed.kicad_pcb"), str(int(b)), "0"] + FLAGS, cwd=root, env=env, stdout=lo, stderr=er)
    return bid, int(b), r.returncode


if __name__ == "__main__":
    with ThreadPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 2) as ex:
        print(json.dumps(list(ex.map(run, BOARDS))))
