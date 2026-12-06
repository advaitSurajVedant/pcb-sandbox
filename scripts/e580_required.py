"""E580: required-connection count of each unclean board's designer-position input vs the pin74 row (no routing).
Writes runs/e580/required.md and runs/e580/required.json. usage: uv run python scripts/e580_required.py"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "router"))
import e580_launch as L  # noqa: E402
from eval import e2e, metrics  # noqa: E402

out = ROOT / "runs/e580"
res = []
for r in L.boards():
    b = r["board"]
    exp = r["tiers"]["detail"]["required"]
    row = {"board": b, "ours": exp}
    try:
        placed = e2e.copy_board(L.DESIGNER / b / "reference.kicad_pcb", out / "req" / b / "placed.kicad_pcb")
        e2e.input_rules(L.V10 / b / "place" / "input.kicad_pcb", placed)
        row["designer"] = metrics.required_connections(placed)["required"]
        row["equal"] = row["designer"] == exp
    except Exception as e:  # noqa: BLE001
        row["designer"], row["equal"], row["error"] = None, None, str(e)[:100]
    res.append(row)
    print(json.dumps(row), file=sys.stderr)
(out / "required.json").write_text(json.dumps(res, indent=1))
lines = ["| board | ours (pin74 row) | designer layout | equal? |", "|---|---|---|---|"]
lines += [f"| {x['board']} | {x['ours']} | {x['designer']} | {x['equal']} |" for x in res]
(out / "required.md").write_text("\n".join(lines) + "\n")
print(json.dumps({"boards": len(res), "unequal": [x["board"] for x in res if x["equal"] is not True]}))
