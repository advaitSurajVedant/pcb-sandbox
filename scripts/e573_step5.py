"""E573 step 5 (offline read): epapercard opens per net, teensy-fx needless vias per net, ExG bundles. -> runs/e573/step5.json"""
import importlib.util
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
AP = importlib.util.module_from_spec(_sp)
sys.modules["autopsy"] = AP
_sp.loader.exec_module(AP)
out, bd = ROOT / "runs/e573/out", ROOT / "runs/e573/boards"
EP = "pcbench__epapercard_epapercard"
TF = "pcbench__kitspace_teensy-fx"
EX = "pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield_Test_Board_all_panelled"
res = {}


def load(i):
    return (str(out / i / "routed.kicad_pcb"), str(bd / i / "input.kicad_pcb"), str(bd / i / "designer.kicad_pcb"))


def netinfo(b, name):
    ls = {b["layers"][t[5]] for t in b["tracks"] if b["nets"][t[6]] == name}
    mm = sum(math.hypot(t[2] - t[0], t[3] - t[1]) for t in b["tracks"] if b["nets"][t[6]] == name)
    nv = sum(1 for v in b["vias"] if v[4] and b["nets"][v[4]] == name)
    zl = sorted({b["layers"][z[0]] for z in b["zones"] if z[1] and b["nets"][z[1]] == name})
    return {"layers": sorted(ls), "mm": round(mm, 1), "vias": nv, "zone_layers": zl}


# C1
r, i, d = load(EP)
b, bi, bd_ = AP.parse_board(Path(r)), AP.parse_board(Path(i)), AP.parse_board(Path(d))
a = AP.autopsy(r, i, d)
opens = AP.ratsnest(b, max_pads=5000)
rows = []
for o in opens:
    nm = b["nets"][o[4]]
    rows.append({"net": nm, "power": AP._is_power(nm), "ours": netinfo(b, nm), "designer": netinfo(bd_, nm)})
res["C1"] = {"opens": rows, "designer_vias_total": len(bd_["vias"]), "ours_vias_total": len(b["vias"]),
             "designer_zones": [[bd_["layers"][z[0]], bd_["nets"][z[1]] if z[1] else ""] for z in bd_["zones"]],
             "designer_via_nets": sorted({bd_["nets"][v[4]] for v in bd_["vias"] if v[4]}),
             "thru_pads_nets": sorted({b["nets"][p[7]] for p in b["pads"] if p[7] and len(p) > 6 and p[6] and bin(p[6]).count("1") > 1})}
# C2
r, i, d = load(TF)
b, bi, bd_ = AP.parse_board(Path(r)), AP.parse_board(Path(i)), AP.parse_board(Path(d))
vp = AP.via_plan_only(r, i, d)
seg = AP.ratsnest(bi, max_pads=5000)
br = AP.bundles_only(i, r, d)
bnets = {n for x in br["list"] for n in x["nets"]}
cross = AP._cross_adj(seg, 20.0)
# planar nets: recompute as in via_plan (nets with all connections ok) via needless_xy match
need = [tuple(p) for p in vp["needless_xy"]]
per = {}
for v in b["vias"]:
    if v[4] and (round(v[0], 2), round(v[1], 2)) in need:
        per.setdefault(b["nets"][v[4]], []).append([v[0], v[1]])
c2 = []
for nm, vs in per.items():
    c2.append({"net": nm, "n": len(vs), "in_bundle": nm in bnets, "ours": netinfo(b, nm), "designer": netinfo(bd_, nm)})
res["C2"] = {"needless": vp["needless_vias"], "designer_needless": vp.get("designer_needless_vias"), "nets": c2,
             "bundles": br["bundles"], "score": br.get("score")}
# C3
r, i, d = load(EX)
br = AP.bundles_only(i, r, d)
rows = []
for x in br["list"]:
    rows.append({k: x.get(k) for k in ("a", "b", "wires", "order", "ours_mm", "designer_mm", "ours_vias", "designer_vias",
                                       "ours_vias_grouped", "designer_vias_grouped", "counted_nets")})
    rows[-1]["lost"] = round((x.get("designer_mm") or 0) - min(x.get("ours_mm") or 0, x.get("designer_mm") or 0), 1)
    rows[-1]["nets"] = x["nets"][:12]
res["C3"] = {"score": br.get("score"), "kept": br.get("kept_mm"), "designer_mm": br.get("designer_mm"), "list": rows}
(ROOT / "runs/e573/step5.json").write_text(json.dumps(res, indent=1, default=str))
print("ok")
