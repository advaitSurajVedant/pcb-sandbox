"""E584 step3: KiCad DRC on 3 designer boards; compare courtyard pairs with our P0 pairs."""
import json, subprocess, re
boards = ["FlashProgrammer_flash_programmer", "PCB_small_halogen_replacement", "Mini-Ultra-8-MHz_RS-MINI-ULTRA-8"]
import glob
k = json.load(open("runs/e584/p0_kinds.json"))
res = []
for pre in ("FlashProgrammer", "PCB_small_halogen", "Mini-Ultra"):
    name = [x for x in k if x.startswith(pre)][0]
    src = "data/boards/placement/%s/reference.kicad_pcb" % name
    out = "runs/e584/kidrc_%s.json" % pre
    r = subprocess.run(["tools/kicad-cli", "pcb", "drc", "--format", "json", "--severity-all", "-o", out, src],
                       capture_output=True, text=True)
    try:
        j = json.load(open(out))
    except Exception as e:
        print(pre, r.returncode, repr(e)[:80], r.stderr[-200:])
        continue
    ours = {frozenset(p) for p in k[name]["pairs"]}
    kc = set()
    types = {}
    for v in j.get("violations", []):
        types[v["type"]] = types.get(v["type"], 0) + 1
        if "courtyard" in v["type"]:
            refs = re.findall(r"(?:Footprint|footprint) ([A-Za-z0-9_.\-]+)", " ".join(i.get("description", "") for i in v.get("items", [])))
            if len(refs) >= 2:
                kc.add(frozenset(refs[:2]))
    res.append((pre, len(ours), len(kc), len(ours & kc), types))
    print(pre, "ours", len(ours), "kicad courtyard", len(kc), "both", len(ours & kc), {a: b for a, b in types.items() if "court" in a or "overlap" in a or "outside" in a})
