"""E581: cause split of the opens of E580's designer-position routed boards (runs/e580/out/r1/<b>/routed.kicad_pcb,
input placed.kicad_pcb). Same autopsy() call as scripts/e580_causes.py. Writes runs/e581/designer_causes.md.
usage: uv run python scripts/e581_designer_causes.py"""
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "router"))
import e580_launch as L  # noqa: E402

spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
A = importlib.util.module_from_spec(spec)
sys.modules["autopsy"] = A
spec.loader.exec_module(A)
OUT = ROOT / "runs/e580/out/r1"
keys = ["free", "via", "wires", "walled"]
res = []
for r in L.boards():
    b = r["board"]
    d = OUT / b
    row = {"board": b}
    try:
        a = A.autopsy(d / "routed.kicad_pcb", d / "placed.kicad_pcb", A._designer(ROOT, b), kicad=True)
        row.update(opens=a["opens"], classes=a["classes"])
    except Exception as e:  # noqa: BLE001
        row["error"] = f"{type(e).__name__}: {str(e)[:150]}"
    res.append(row)
    print(json.dumps(row)[:200], file=sys.stderr)
lines = ["| board | designer-pos opens | " + " | ".join(keys) + " |", "|---|---|" + "---|" * 4]
tot = {k: 0 for k in keys}
for x in res:
    c = x.get("classes") or {}
    for k in keys:
        tot[k] += c.get(k, 0) or 0
    lines.append(f"| {x['board']} | {x.get('opens', x.get('error'))} | " + " | ".join(str(c.get(k, 0)) for k in keys) + " |")
lines.append(f"| TOTAL | {sum(x.get('opens') or 0 for x in res)} | " + " | ".join(str(tot[k]) for k in keys) + " |")
(ROOT / "runs/e581").mkdir(exist_ok=True)
(ROOT / "runs/e581/designer_causes.md").write_text("\n".join(lines) + "\n")
print(json.dumps({"total": tot, "errors": [x["board"] for x in res if "error" in x]}))
