"""E605 P1: our copper on Inner2 for ExG chip nets, and what autopsy's plane check sees. Writes runs/e605/inner2.md."""
import importlib.util
import json
import sys
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
au = importlib.util.module_from_spec(spec)
sys.modules["autopsy"] = au
spec.loader.exec_module(au)
mm = pcbnew.ToMM
A = ROOT / "runs/autopsy/fr-keepout@v74-e14-q1/dev-v2-rs2"
d = json.load(open(A / "pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield.json"))
ours = pcbnew.LoadBoard(str(ROOT / d["routed"]))
des = pcbnew.LoadBoard(d["designer"])
rep = ROOT / "runs/e605/report.md"
nets = [ln.split("|")[1].strip() for ln in rep.read_text().splitlines()
        if "F.Cu,Inner2.Cu" in ln and ln.count("|") > 5 and ln.split("|")[2].strip() == "2"]
L = []
tot_in2 = 0.0
n_with = 0
for n in nets:
    per = {}
    for t in ours.GetTracks():
        if t.GetNetname() == n and t.Type() == pcbnew.PCB_TRACE_T:
            per[ours.GetLayerName(t.GetLayer())] = per.get(ours.GetLayerName(t.GetLayer()), 0) + mm(t.GetLength())
    spans = set()
    for t in ours.GetTracks():
        if t.GetNetname() == n and t.Type() == pcbnew.PCB_VIA_T:
            spans.add((ours.GetLayerName(t.TopLayer()), ours.GetLayerName(t.BottomLayer()), str(t.GetViaType())))
    i2 = per.get("Inner2.Cu", 0)
    tot_in2 += i2
    n_with += i2 > 0
    L.append(f"{n}: {({k: round(v, 1) for k, v in per.items()})} vias {sorted(spans)}")
# autopsy view
Path("/tmp").mkdir(exist_ok=True)
pb = au.parse_board(str(ROOT / d["routed"]))
pd = au.parse_board(d["designer"])
planes = au._planes(pd)
print("autopsy layers ours:", pb["layers"], "designer:", pd["layers"])
print("ours signal_mm:", au._signal_mm(pb, planes), "designer:", au._signal_mm(pd, planes))
print("ours mm on In2.Cu/Inner2.Cu by autopsy:", {n: round(sum(((t[2]-t[0])**2+(t[3]-t[1])**2)**.5 for t in pb["tracks"] if pb["layers"][t[5]]==n),1) for n in pb["layers"]})
print("nets", len(nets), "with Inner2 track", n_with, "mm", round(tot_in2, 1))
print("planes:", {k: len(v) for k, v in planes.items()})
print("plane zone nets:", {k: v[:5] for k, v in planes.items()})
print("ours board layer names:", [ours.GetLayerName(i) for i in ours.GetEnabledLayers().CuStack()])
print("designer layer names:", [des.GetLayerName(i) for i in des.GetEnabledLayers().CuStack()])
for ln in L[:12]:
    print(ln[:160])
