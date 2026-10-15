"""pcb-6ixe step 2: table ON (halo 0.5, rows in step2/on) vs stored OFF (step1/rows.jsonl), scorer fields only."""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1] / "runs/builder/placement-v10"
B = ["ThinkerShield_ThinkerShield", "FlashProgrammer_flash_programmer",
     "kitspace_USB-C-Screen-Adapter-LDR6023SS", "VariableGainAmplifier_AnalogFrontEnd"]


def cell(r):
    j = r["tiers"]["detail"]["required_joins"]
    return f'{j["all"] - j["made"]}{"*" if r["P0_ok"] and r["tiers"]["clean_pass"] else ""}'


def load(p):
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]


off, on = load(R / "step1/rows.jsonl"), load(R / "step2/on/rows.jsonl")
out = {}
for b in B:
    out[b] = {"off": [cell(r) for r in sorted(off, key=lambda r: r["run"]) if r["board"] == b],
              "on": [cell(r) for r in sorted(on, key=lambda r: r["run"]) if r["board"] == b]}
(R / "step2/table.json").write_text(json.dumps(out, indent=1))
for b, v in out.items():
    print(b[:28], "OFF", v["off"], "ON", v["on"])
