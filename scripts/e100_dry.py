"""E100 dry: bus core alone with PCB_E100_ORACLE_LAYER=1 (PCB_E091=1 PCB_E096=1) on the 3 bus boards; the core's input is
the E077 workdir arm0 with the designer's bus copper beside it in arm1 (runs/builder/e077/run). usage: e100_dry.py run|measure.
Writes runs/builder/e100/<board>/on/core.kicad_pcb and, on measure, runs/builder/e100/dry.json (off numbers = E098 w0)."""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT + "/scripts")
import e098_measure as m  # noqa: E402

D = ROOT + "/runs/builder/e077/run/"
O = ROOT + "/runs/builder/e100/"


def run_one(b):
    d = f"{O}{b}/won"
    os.makedirs(d, exist_ok=True)
    src = f"{D}{b}/arm0/input.kicad_pcb"
    for ext in (".kicad_pro", ".kicad_dru"):
        if os.path.isfile(src.replace(".kicad_pcb", ext)):
            subprocess.run(["cp", src.replace(".kicad_pcb", ext), f"{d}/core{ext}"])
    env = dict(os.environ, PCB_E091="1", PCB_E096="1", PCB_E100_ORACLE_LAYER="1")
    r = subprocess.run(["/usr/bin/python3", "-m", "router.bundle_core", src, f"{d}/core.kicad_pcb", "600", "0", "--core-only"],
                       capture_output=True, text=True, cwd=ROOT, env=env, timeout=900)
    open(f"{d}/core.log", "w").write("\n".join(x for x in (r.stdout + r.stderr).splitlines() if "Debug:" not in x)[-3000:])
    return b, r.returncode


def measure():
    out = {}
    for b in m.BOARDS:
        inp = m.parse(f"{D}{b}/arm0/input.kicad_pcb")
        des = m.parse(f"{D}{b}/arm1/input.kicad_pcb")
        m.O = O
        row = {"on": m.measure(b, "on", inp, des)}
        m.O = ROOT + "/runs/builder/e098/"
        row["off"] = m.measure(b, "0", inp, des)
        log = open(f"{O}{b}/won/core.log").read()
        row["oracle_log"] = [ln for ln in log.splitlines() if "E100" in ln][:2]
        out[b] = row
    json.dump(out, open(O + "dry.json", "w"), indent=1)
    for b, r in out.items():
        print(b, "off", r["off"]["nets_laid"], r["off"]["on_designer_layer"], "on", r["on"]["nets_laid"],
              r["on"]["on_designer_layer"], "overlap", r["off"]["overlap_mm"], r["on"]["overlap_mm"], r["oracle_log"])


if __name__ == "__main__":
    if sys.argv[1] == "run":
        with ThreadPoolExecutor(3) as ex:
            for b, rc in ex.map(run_one, m.BOARDS):
                print(b, rc)
    else:
        measure()
