"""E104 dry: bus core alone with PCB_E100_ORACLE_LAYER=1 PCB_E104_PADVIA=1 on the 3 bus boards (as e100_dry.py, dir wonv).
usage: e104_dry.py run|measure. measure writes runs/builder/e104/dry.json: per board nets laid, share of drawn bus copper
on the designer's layer, overlap mm with the designer's other-net copper, vias added vs the designer's on the bus nets,
core log lines (overlaps, pad vias made/refused)."""
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT + "/scripts")
import e098_measure as m  # noqa: E402

D = ROOT + "/runs/builder/e077/run/"
O = ROOT + "/runs/builder/e104/"


def run_one(b):
    d = f"{O}{b}/wonv"
    os.makedirs(d, exist_ok=True)
    src = f"{D}{b}/arm0/input.kicad_pcb"
    for ext in (".kicad_pro", ".kicad_dru"):
        if os.path.isfile(src.replace(".kicad_pcb", ext)):
            subprocess.run(["cp", src.replace(".kicad_pcb", ext), f"{d}/core{ext}"])
    env = dict(os.environ, PCB_E091="1", PCB_E096="1", PCB_E100_ORACLE_LAYER="1", PCB_E103_PADVIA="1", PCB_E104_STAGGER="1")
    r = subprocess.run(["/usr/bin/python3", "-m", "router.bundle_core", src, f"{d}/core.kicad_pcb", "600", "0", "--core-only"],
                       capture_output=True, text=True, cwd=ROOT, env=env, timeout=900)
    open(f"{d}/core.log", "w").write("\n".join(x for x in (r.stdout + r.stderr).splitlines() if "Debug:" not in x)[-6000:])
    return b, r.returncode


def vias(path):
    t = open(path).read()
    nets = {int(x.group(1)): x.group(2) for x in re.finditer(r'\n\t\(net (\d+) "([^"]*)"\)', t)}
    out = {}
    for x in re.finditer(r'\(via\b.*?\(net (\d+)\)', t, re.S):
        n = nets.get(int(x.group(1)), "?")
        out[n] = out.get(n, 0) + 1
    return out


def measure():
    out = {}
    for b in m.BOARDS:
        inp = m.parse(f"{D}{b}/arm0/input.kicad_pcb")
        des = m.parse(f"{D}{b}/arm1/input.kicad_pcb")
        m.O = O
        row = m.measure(b, "onv", inp, des)
        core_v = vias(f"{O}{b}/wonv/core.kicad_pcb")
        base_v = vias(f"{D}{b}/arm0/input.kicad_pcb")
        des_v = vias(f"{D}{b}/arm1/input.kicad_pcb")
        segs = m.parse(f"{O}{b}/wonv/core.kicad_pcb")
        nets = {s[6] for s in m.new_segs(segs, inp)}
        row["vias_ours"] = sum(core_v.values()) - sum(base_v.values())
        row["vias_designer_same_nets"] = sum(des_v.get(n, 0) for n in nets)
        log = open(f"{O}{b}/wonv/core.log").read()
        row["log"] = [ln[:220] for ln in log.splitlines() if re.search(r"padvia|kept_on_pad|E100 oracle|overlaps|dropped_padvia", ln)][:4]
        out[b] = row
    os.makedirs(O, exist_ok=True)
    json.dump(out, open(O + "dry.json", "w"), indent=1)
    for b, r in out.items():
        print(b, {k: r[k] for k in ("nets_laid", "our_mm", "on_designer_layer", "overlap_mm", "vias_ours", "vias_designer_same_nets")})
        for ln in r["log"]:
            print("   ", ln)


if __name__ == "__main__":
    if sys.argv[1] == "run":
        with ThreadPoolExecutor(3) as ex:
            for b, rc in ex.map(run_one, m.BOARDS if len(sys.argv) < 3 else sys.argv[2].split(",")):
                print(b, rc)
    else:
        measure()
