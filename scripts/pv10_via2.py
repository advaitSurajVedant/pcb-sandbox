import json
import re
import glob

R = "runs/builder/placement-v10/step1/r1/"
for name in ("NiMH-Charger", "Photodiode_dethead", "shutter_Shutter_V4"):
    b = glob.glob(R + name + "*")[0]
    txt = open(b + "/routed.kicad_pcb").read()
    vs = re.findall(r"\(via\s+\(at [^)]*\)\s*\(size ([\d.]+)\)\s*\(drill ([\d.]+)\)", txt)
    pl = open(b + "/placed.kicad_pcb").read()
    pv = re.findall(r"\(via\s+\(at [^)]*\)\s*\(size ([\d.]+)\)\s*\(drill ([\d.]+)\)", pl)
    print(name, "routed vias", {v: vs.count(v) for v in set(vs)}, "placed", len(pv))
    print(" setup", re.findall(r"\(via_size ([\d.]+)\)|\(via_drill ([\d.]+)\)", pl)[:3],
          re.findall(r"min_via_annular_width\W+([\d.]+)", open(b + "/placed.kicad_pro").read()))
    rs = json.load(open(glob.glob("runs/referee/pcb-mrxc/s2a/place-v2-rs/" + name + "*/input.rules.json")[0]))
    print(" ruleset", {k: v["value"] for k, v in rs["board_rules"].items() if "via" in k or "annular" in k})
    d = json.load(open(b + "/routed_drc.json"))
    an = [v for v in d.get("violations", []) if v.get("type") == "annular_width"][:1]
    print(" ", json.dumps(an)[:350])
