"""E164 pool: pick 24 pcbench boards with 50-250 connections (ratsnest of unrouted.kicad_pcb), excluding targets,
dev-v2 and place-v2 boards. Deterministic: boards in md5 order. Out: runs/builder/e164/pool.json."""
import hashlib, json, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "tools"))
import autopsy as A
bd = Path.home() / "pcb-data/pcbench"
excl = {"kitspace_PSLab", "karabas-nano_karabas-nano-revB", "OpenHardwareExG_Shield_OpenHardwareExG_Shield"}
for s in ("dev-v2-rs", "place-v2-rs"):
    excl |= {p.name[len("pcbench__"):] for p in (root / "eval/suites/rs" / s).iterdir() if p.name.startswith("pcbench__")}
names = sorted((p.name for p in bd.iterdir() if p.name not in excl and "120" not in p.name),
               key=lambda n: hashlib.md5(n.encode()).hexdigest())
out = []
for n in names:
    try:
        b = A.parse_board(bd / n / "unrouted.kicad_pcb")
        c = len(A.ratsnest(b, max_pads=5000))
    except Exception:
        continue
    if 50 <= c <= 250:
        out.append({"board": n, "connections": c})
    if len(out) >= 24:
        break
(root / "runs/builder/e164").mkdir(parents=True, exist_ok=True)
json.dump(out, open(root / "runs/builder/e164/pool.json", "w"), indent=1)
print(len(out), "scanned to", n[:20])
