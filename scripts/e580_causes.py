"""E580: cause split (free/via/wires/walled) of the opens of the stored end-to-end run's unclean boards.
The run's boards sit directly under the suite folder (no s<k>/), which tools/autopsy.py run-dir mode does not look for;
this calls autopsy() on each routed.kicad_pcb with place/input.kicad_pcb. Writes runs/e580/causes.md + causes.json.
usage: uv run python scripts/e580_causes.py"""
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

res = []
for r in L.boards():
    b = r["board"]
    d = L.V10 / b
    row = {"board": b, "e2e_opens": r["tiers"]["detail"]["unconnected_legal"]}
    try:
        a = A.autopsy(d / "routed.kicad_pcb", d / "place" / "input.kicad_pcb", A._designer(ROOT, b), kicad=True)
        row.update(opens=a["opens"], classes=a["classes"], zone_joined=a.get("zone_joined"), kicad_error=a.get("kicad_error"))
    except Exception as e:  # noqa: BLE001
        row["error"] = f"{type(e).__name__}: {str(e)[:150]}"
    res.append(row)
    print(json.dumps(row)[:300], file=sys.stderr)
(ROOT / "runs/e580/causes.json").write_text(json.dumps(res, indent=1, default=str))
keys = ["free", "via", "wires", "walled"]
lines = ["| board | e2e opens | autopsy opens | " + " | ".join(keys) + " |", "|---|---|---|" + "---|" * len(keys)]
tot = {k: 0 for k in keys}
for x in res:
    c = x.get("classes") or {}
    for k in keys:
        tot[k] += c.get(k, 0) or 0
    lines.append(f"| {x['board']} | {x['e2e_opens']} | {x.get('opens', x.get('error'))} | " + " | ".join(str(c.get(k, 0)) for k in keys) + " |")
lines.append(f"| TOTAL | {sum(x['e2e_opens'] for x in res)} | {sum(x.get('opens') or 0 for x in res)} | " + " | ".join(str(tot[k]) for k in keys) + " |")
(ROOT / "runs/e580/causes.md").write_text("\n".join(lines) + "\n")
print(json.dumps({"total": tot, "errors": [x["board"] for x in res if "error" in x]}))
