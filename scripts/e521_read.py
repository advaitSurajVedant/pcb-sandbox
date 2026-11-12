import json, sys
from pathlib import Path
base = Path("runs/eval/fr-keepout@v68-e14-c1/dev-v2-rs2")
for b in ("pcbench__karabas-nano_karabas-nano-revB", "pcbench__Aleste-520EX_aleste", "pcbench__kitspace_PSLab"):
    for s in sorted((base / b).glob("s*")):
        j = None
        log = s / "candidate.log"
        if log.exists():
            for ln in log.read_text(errors="replace").splitlines():
                if ln.startswith('{"router"'):
                    j = json.loads(ln)
        st = list(s.glob("stages"))
        fw = list((s / "fr-work").glob("*"))[:6]
        print(b[8:30], s.name, "stages" if st else "nostages", [p.name for p in fw])
        if j:
            print("  ", {k: (j.get(k) or {}).get("deleted") if isinstance(j.get(k), dict) else None for k in ("legalize", "dangling", "starved")}, "fb", (j.get("fallback") or {}).get("cleanup"))
