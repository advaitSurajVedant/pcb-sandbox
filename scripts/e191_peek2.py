import importlib.util, sys, json
from pathlib import Path
s = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
A = importlib.util.module_from_spec(s); sys.modules["autopsy"] = A; s.loader.exec_module(A)
for name, cost in [("decelerator4030_decelerator4030", "default"), ("Own-Mailbox-Hardware_mailbox", "default"), ("Own-Mailbox-Hardware_mailbox", "100")]:
    w = Path("runs/builder/e185/work") / name / cost
    out = {}
    for f in ("input", "routed"):
        b = A.parse_board(w / f"{f}.kicad_pcb")
        rs = A.ratsnest(b)
        out[f] = {"pads": len(b["pads"]), "padsnet": sum(1 for p in b["pads"] if p[7]), "nets": len(b["nets"]), "rat": len(rs),
                  "tracks": len(b["tracks"]), "vias": len(b["vias"])}
    print(name[:10], cost, json.dumps(out))
