import json,re
from pathlib import Path
A=Path("runs/autopsy/fr-keepout@v68-e14-c1/dev-v2-rs2")
E=Path("runs/eval/fr-keepout@v68-e14-c1/dev-v2-rs2")
for b in ("pcbench__karabas-nano_karabas-nano-revB","pcbench__Aleste-520EX_aleste","pcbench__kitspace_PSLab"):
    d=json.load(open(A/(b+".json")))
    print(b[8:28],d.get("opens"),d.get("classes"))
    log=(E/b/"s0/candidate.log").read_text(errors="replace")
    print("  ring mentions:",sorted(set(re.findall(r'"?ring[a-z_]*"?\s*[:=]\s*[^,}]{0,30}',log)))[:5])
    ops=d.get("open_list") or d.get("connections") or []
    print("  keys",[k for k in d if isinstance(d[k],list)][:6])
