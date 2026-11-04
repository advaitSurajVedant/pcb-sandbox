import json, subprocess, sys
from pathlib import Path
sys.path.insert(0, ".")
from router.fr_keepout import trunk_fix
R = Path("runs/structure-freeze/dev-v2-rs2")
al = R / "pcbench__Aleste-520EX_aleste/input.kicad_pcb"
k = trunk_fix.board_key(al)
d = json.load(open("runs/builder/e322_s3/kept.json")); d["board_key"] = k; d["board"] = "pcbench__Aleste-520EX_aleste"
Path("data/trunks").mkdir(exist_ok=True); json.dump(d, open(f"data/trunks/{k}.json", "w"))
print("aleste", k, len(d["segments"]))
Path("data/trunks-trial").mkdir(exist_ok=True)
for short, full in (("karabas", "pcbench__karabas-nano_karabas-nano-revB"), ("p8000", "pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator"), ("pslab", "pcbench__kitspace_PSLab")):
    inp = R / full / "input.kicad_pcb"; k = trunk_fix.board_key(inp)
    tmp = Path("runs/builder/e329") / f"{short}_kept.json"
    r = subprocess.run(["/usr/bin/python3", "-m", "router.fr_keepout.trunk_fix", "extract", f"runs/builder/e326/{short}/lay.kicad_pcb", str(tmp), str(tmp.with_suffix(".kicad_pcb"))], capture_output=True, text=True)
    st = r.stdout.strip().splitlines()[-1:] 
    d = json.load(open(tmp)); d["board_key"] = k; d["board"] = full
    json.dump(d, open(f"data/trunks-trial/{k}.json", "w"))
    print(short, k, len(d["segments"]), st, r.stderr[-100:])
