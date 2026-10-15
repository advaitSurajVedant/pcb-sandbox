import json
import glob
import re

R = "runs/builder/placement-v10/step1/"
t = json.load(open(R + "table.json"))["boards"]
for k, v in t.items():
    if k.startswith(("Photodiode", "shutter", "NiMH")):
        print(k[:24], v["class"], {r: (x["open"], x["errs"], x["req"]) for r, x in v["per_run"].items()})
b = [p for p in glob.glob(R + "r1/NiMH*")][0]
txt = open(b + "/routed.kicad_pcb").read()
vias = re.findall(r"\(via[^\n]*?\(size ([\d.]+)\)[^\n]*?\(drill ([\d.]+)\)", txt)
print("routed vias", sorted(set(vias))[:5], len(vias))
pcb = open(b + "/placed.kicad_pcb").read()
print("placed vias", sorted(set(re.findall(r"\(via[^\n]*?\(size ([\d.]+)\)[^\n]*?\(drill ([\d.]+)\)", pcb)))[:5])
print("setup", re.findall(r"\(via_size [\d.]+\)|\(via_drill [\d.]+\)", pcb)[:4])
pro = json.load(open(b + "/placed.kicad_pro"))
print("pro rules", {k: v for k, v in pro["board"]["design_settings"]["rules"].items() if "via" in k or "annular" in k})
print("dru", open(b + "/placed.kicad_dru").read()[:400])
rs = glob.glob("runs/referee/pcb-mrxc/s2a/place-v2-rs/NiMH*/input.rules.json")
print(rs and open(rs[0]).read()[:500])
