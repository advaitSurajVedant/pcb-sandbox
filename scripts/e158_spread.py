"""E158 step 1: read the 64 E157 planner runs on legal copper.
Per run: left, connections, vias, bundles2 from res.json; DRC errors (eval.drc, rules from input).
Writes runs/builder/e158/spread.jsonl (informational)."""
import collections
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from eval import drc, metrics  # noqa: E402


def one(p):
    res = json.load(open(p / "res.json"))
    plan = p / "plan.kicad_pcb"
    out = {k: res.get(k) for k in ("connections", "left", "vias", "bundles2", "wall_s")}
    out.update(board=p.parent.name, seed=int(p.name[1:]))
    if "left" not in res or not plan.exists():
        out["error"] = res.get("error", "no plan")
        return out
    try:
        r = drc.run(plan, rules_from=p / "input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
        vs = [v for v in r["report"].get("violations") or [] if metrics._is_error(v)]
        out["drc_errors"] = len(vs)
        out["drc_types"] = dict(collections.Counter(v["type"] for v in vs))
    except Exception as e:  # noqa: BLE001
        out["error"] = "drc " + str(e)[:100]
    return out


if __name__ == "__main__":
    d = root / "runs/builder/e157"
    boards = ["OpenHardwareExG_Shield_OpenHardwareExG_Shield", "kitspace_PSLab",
              "karabas-nano_karabas-nano-revB", "P8000_WDC_Emulator_P8000_WDC_Emulator"]
    jobs = [d / b / ("s%d" % s) for b in boards for s in range(16)]
    o = root / "runs/builder/e158"
    o.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(12) as ex, open(o / "spread.jsonl", "w") as f:
        for r in ex.map(one, jobs):
            f.write(json.dumps(r) + "\n")
            f.flush()
