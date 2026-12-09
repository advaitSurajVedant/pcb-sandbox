"""E604: DRC errors by type, E604 rows v stored v74 t1 boards (same evaluator policy). Writes runs/e604/drc_types.md."""
import json
import sys
from pathlib import Path

sys.path.insert(0, ".")
from eval import drc, metrics

R = Path("runs/eval/fr-keepout@v74-e14-t1/dev-v2-rs2")
M = {"P8000": "pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator", "srambo": "pcbench__srambo_1_srambo_1",
     "tiny8088": "pcbench__tiny-8088_Computer", "Control": "pcbench__kitspace_Control_20Board"}
rows = [json.loads(line) for line in open("runs/e604/rows.jsonl")]
cache = {}


def bt(b, inp):
    key = str(b)
    if key not in cache:
        s = drc.run(b, rules_from=inp, severity_overrides=metrics.POLICY)
        cache[key] = {t: c.get("error", 0) for t, c in s["by_type"].items() if c.get("error", 0)}
    return cache[key]


out = ["# E604 DRC errors by type (error severity, evaluator POLICY, input rules)", "",
       "| board | row | errors by type |", "|---|---|---|"]
for r in rows:
    d = R / M[r["board"]] / "s0"
    if not r.get("routed"):
        continue
    try:
        ours = bt(r["routed"], d / "input.kicad_pcb")
        st = bt(d / "routed.kicad_pcb", d / "input.kicad_pcb")
    except Exception as e:
        ours, st = {"FAIL": str(e)[:80]}, {}
    new = {t: n for t, n in ours.items() if n > st.get(t, 0)}
    out.append(f"| {r['board']} | ours c{r['cost']} | {ours} |")
    out.append(f"| {r['board']} | stored v74 t1 | {st} |")
    out.append(f"| {r['board']} | NEW vs stored | {new} |")
Path("runs/e604/drc_types.md").write_text("\n".join(out) + "\n")
print("\n".join(out)[:1800])
