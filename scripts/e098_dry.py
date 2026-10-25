"""E098 dry: bus core alone (--core-only, PCB_E091=1 PCB_E096=1 as E096 arm 3), steering off vs on (w values), on the 3 bus
boards. usage: e098_dry.py run [w ...] | measure. Writes runs/builder/e098/<board>/w<w>/core.kicad_pcb and dry.json."""
import collections
import json
import math
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = ROOT + "/runs/builder/e077/e096run/"
D = ROOT + "/runs/builder/e077/run/"
O = ROOT + "/runs/builder/e098/"
BOARDS = ["bobc_matrix_clock", "clock_cb2", "kitspace_120-channel-test-board"]
sys.path.insert(0, ROOT + "/scripts")


def run_one(b, w):
    d = f"{O}{b}/w{w}"
    os.makedirs(d, exist_ok=True)
    src = f"{R}{b}/arm0/input.kicad_pcb"
    for ext in (".kicad_pro", ".kicad_dru"):
        if os.path.isfile(src.replace(".kicad_pcb", ext)):
            subprocess.run(["cp", src.replace(".kicad_pcb", ext), f"{d}/core{ext}"])
    env = dict(os.environ, PCB_E091="1", PCB_E096="1")
    if w != "0":
        env.update(PCB_E098_PEN=f"{O}pens/{b}.npz", PCB_E098_W=w)
    r = subprocess.run(["/usr/bin/python3", "-m", "router.bundle_core", src, f"{d}/core.kicad_pcb", "600", "0", "--core-only"],
                       capture_output=True, text=True, cwd=ROOT, env=env, timeout=900)
    open(f"{d}/core.log", "w").write("\n".join(x for x in (r.stdout + r.stderr).splitlines() if "Debug:" not in x)[-3000:])
    return b, w, r.returncode


def main():
    ws = sys.argv[2:] or ["0", "0.3", "1", "3"]
    jobs = [(b, w) for b in BOARDS for w in ws]
    with ThreadPoolExecutor(12) as ex:
        for b, w, rc in ex.map(lambda a: run_one(*a), jobs):
            print(b, w, rc)


if __name__ == "__main__":
    if sys.argv[1] == "run":
        main()
