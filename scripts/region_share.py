import sys, json
sys.path.insert(0, ".")
from pathlib import Path
from router.fr_keepout import regions
rows = {}
for d in sorted(Path("runs/builder/pcb-ykr5/step1/cases").iterdir()):
    try:
        pd = regions.pad_dump(str(d / "input.kicad_pcb"))
    except Exception as e:
        continue
    if pd["pads"] <= 250:
        continue
    sp = regions.split(pd["nets"])
    multi = [n for n, p in pd["nets"].items() if len(p) >= 2]
    inside = sum(len(r) for r in sp["regions"])
    pads_in = sum(len(pd["nets"][n]) for r in sp["regions"] for n in r)
    pads_all = sum(len(pd["nets"][n]) for n in multi)
    rows[d.name.split("__")[-1][:28]] = [pd["pads"], len(multi), inside, round(pads_in / max(1, pads_all), 2)]
json.dump(rows, open("runs/builder/fr-regions-v1/share.json", "w"), indent=0)
print(len(rows), "large boards; [pads, nets, nets in a region, pad share in regions]")
for k, v in list(rows.items())[:12]:
    print(k, v)
