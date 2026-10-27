"""E171: P8000 hole rule. -> runs/builder/e171/table.json (informational)"""
import json, re, sys, collections, glob
from pathlib import Path
sys.path.insert(0, ".")
from eval import drc, metrics
OUT = Path("runs/builder/e171"); OUT.mkdir(parents=True, exist_ok=True)
S = "pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator"
V48 = Path(f"runs/eval/fr-keepout@v48-e12-r1/dev-v2-rs2/{S}/s0")
DES = Path("runs/fixtures/P8000_WDC_Emulator_P8000_WDC_Emulator/raw.kicad_pcb")
T = {}


def count(path, rules_from):
    r = drc.run(path, rules_from=rules_from, severity_overrides=metrics.POLICY, return_report=True)
    viol = [v for v in r["report"]["violations"] if v["severity"] == "error"]
    c = collections.Counter(v["type"] for v in viol)
    hole = [v for v in viol if v["type"] in ("hole_clearance", "clearance") and any("hole" in i["description"].lower() or "slot" in i["description"].lower() for i in v["items"])]
    mins = []
    for v in viol:
        if v["type"] == "hole_clearance":
            m = re.search(r"actual ([0-9.]+)", v["description"])
            if m: mins.append(float(m.group(1)))
    return {"errors": dict(c), "hole_clearance": c.get("hole_clearance", 0), "min_actual": min(mins) if mins else None,
            "max_actual": max(mins) if mins else None}


T["v48_P8000"] = count(V48 / "routed.kicad_pcb", V48 / "input.kicad_pcb")
T["designer_P8000"] = count(DES, V48 / "input.kicad_pcb")
T["designer_P8000_own_rules"] = count(DES, DES)
print(json.dumps(T)[:1500])
json.dump(T, open(OUT / "table.json", "w"), indent=1)
