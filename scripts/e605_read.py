"""E605: offline read. ExG chip-side nets (ours v designer) and needless-via sites. Writes runs/e605/report.md."""
import glob
import importlib.util
import json
import math
import sys
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
au = importlib.util.module_from_spec(spec)
sys.modules["autopsy"] = au
spec.loader.exec_module(au)
mm = pcbnew.ToMM


def load(p):
    return pcbnew.LoadBoard(str(p))


def net_vias(b):
    out = {}
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T:
            out.setdefault(t.GetNetname(), []).append(t)
    return out


def net_layers(b, net):
    ls = set()
    for t in b.GetTracks():
        if t.GetNetname() == net and t.Type() == pcbnew.PCB_TRACE_T:
            ls.add(b.GetLayerName(t.GetLayer()))
    return ls


out = []
# ---- table 1: ExG
A = ROOT / "runs/autopsy/fr-keepout@v74-e14-q1/dev-v2-rs2"
d = json.load(open(A / "pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield.json"))
ours = load(ROOT / d["routed"])
des = load(d["designer"])
open_nets = {o["net"] for o in d["list"]}
fps = list(ours.GetFootprints())


def sig(n):
    return n and not au._is_power(n)


chip = max(fps, key=lambda f: len({p.GetNetname() for p in f.Pads() if sig(p.GetNetname())}))
cx = mm(chip.GetPosition().x)
chip_nets = {p.GetNetname() for p in chip.Pads() if sig(p.GetNetname())}
left = []
for n in sorted(chip_nets):
    other = [p for f in fps if f is not chip for p in f.Pads() if p.GetNetname() == n]
    if any(mm(p.GetPosition().x) < cx for p in other):
        left.append(n)
ov, dv = net_vias(ours), net_vias(des)
rows = []
for n in left:
    isopen = n in open_nets
    rows.append((n, len(ov.get(n, [])), len(dv.get(n, [])), isopen,
                 ",".join(sorted(net_layers(ours, n))), ",".join(sorted(net_layers(des, n)))))
routed = [r for r in rows if not r[3]]
gap = sum(1 for r in routed if r[1] > 0 and r[2] == 0)
if len(routed) < 8:
    word = "NO-DATA"
elif gap >= 5:
    word = "EXG-GAP"
elif gap <= 1:
    word = "EXG-MET"
else:
    word = "EXG-SOME"
out.append(f"# E605 report\n\n## Table 1: ExG chip {chip.GetReference()} ({chip.GetValue()}), left-side signal nets (one run, q1)\n")
out.append(f"Nets listed {len(rows)}, open {len(rows)-len(routed)}, counted {len(routed)}; ours vias>0 and designer 0 on {gap} nets.\n")
out.append(f"**Word: {word}** (one run (q1))\n")
out.append("| net | ours vias | designer vias | open | ours layers | designer layers |\n|---|---|---|---|---|---|")
for r in rows:
    out.append(f"| {r[0]} | {r[1]} | {r[2]} | {'yes' if r[3] else 'no'} | {r[4]} | {r[5]} |")

# ---- table 2
T = ROOT / "runs/autopsy/fr-keepout@v74-e14-t1/dev-v2-rs2"
summ = {b["board"]: b for b in json.load(open(T / "summary.json"))["boards"]}
out.append("\n## Table 2: needless vias (v74 t1): AT-PIN <=2 mm from a pad of own net, else MID-ROUTE\n")
out.append("| board | needless | AT-PIN | MID-ROUTE | AT-PIN share | summary.json needless |\n|---|---|---|---|---|---|")
for key in ["karabas-nano", "srambo_1", "P8000"]:
    name = [k for k in summ if key in k][0]
    rd = ROOT / f"runs/eval/fr-keepout@v74-e14-t1/dev-v2-rs2/{name}/s0"
    routed_p, inp = rd / "routed.kicad_pcb", rd / "input.kicad_pcb"
    jf = T / f"{name}.json"
    if jf.exists():
        j = json.load(open(jf))
        xy = j["via_plan"]["needless_xy"]
        des_p = j["designer"]
    else:
        fx = [x for x in glob.glob(str(ROOT / "runs/fixtures/*")) if "P8000" in x][0]
        des_p = fx + "/raw.kicad_pcb"
        vp = au.via_plan_only(routed_p, inp, des_p)
        xy = vp["needless_xy"]
    b = load(routed_p)
    vias = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]
    pads = {}
    for f in b.GetFootprints():
        for p in f.Pads():
            pads.setdefault(p.GetNetname(), []).append((mm(p.GetPosition().x), mm(p.GetPosition().y)))
    at = mid = 0
    for x, y in xy:
        v = min(vias, key=lambda t: math.hypot(mm(t.GetPosition().x) - x, mm(t.GetPosition().y) - y))
        ps = pads.get(v.GetNetname(), [])
        dist = min((math.hypot(px - x, py - y) for px, py in ps), default=1e9)
        if dist <= 2.0:
            at += 1
        else:
            mid += 1
    n = at + mid
    out.append(f"| {key} | {n} | {at} | {mid} | {at/max(n,1):.0%} | {summ[name]['via_plan']['needless_vias']} |")
Path(ROOT / "runs/e605").mkdir(exist_ok=True)
(ROOT / "runs/e605/report.md").write_text("\n".join(out) + "\n")
print(word, len(rows), len(routed), gap)
print("\n".join(out[-5:]))
