"""v47 call 1: run the detour plan helper on every dev-v2-rs2 starter, 8 at a time. No routing."""
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, ".")
from router.fr_keepout import detour

BASE = "runs/eval/fr-keepout@v40-e11-r%d/dev-v2-rs2"
rows = {}
for r in (1, 2, 3):
    for ln in Path((BASE % r) + "/results.jsonl").read_text().splitlines():
        j = json.loads(ln)
        rows.setdefault(j["board"], []).append(j)


def one(b):
    inp = Path(BASE % 1) / b / "s0" / "input.kicad_pcb"
    t = time.time()
    try:
        items = detour._h(["plan", str(inp), str(detour.PLAN_S)], timeout=detour.PLAN_S + 60)["items"]
        err = None
    except Exception as e:
        items, err = [], str(e)[:100]
    rs = rows.get(b, [])
    return {"board": b, "n_planned": len(items), "nets": sorted({str(i.get("net")) for i in items}),
            "plan_s": round(time.time() - t, 1), "err": err,
            "clean3": len(rs) == 3 and all((x.get("tiers") or {}).get("clean_pass") for x in rs),
            "max_rt": max([x.get("runtime_s") or 0 for x in rs] or [0])}


boards = sorted(b.name for b in Path(BASE % 1).iterdir() if (b / "s0" / "input.kicad_pcb").exists())
with ThreadPoolExecutor(8) as ex:
    out = list(ex.map(one, boards))
Path("runs/builder/fr-keepout-v47").mkdir(parents=True, exist_ok=True)
Path("runs/builder/fr-keepout-v47/plan_all.json").write_text(json.dumps(out, indent=1))
pl = [o["board"] for o in out if o["n_planned"]]
np_ = [o for o in out if not o["n_planned"]]
print(json.dumps({"n": len(out), "planned": pl, "acted_clean": [o["board"] for o in out if o["n_planned"] and o["clean3"]],
                  "max_plan_s_notplanned": max([o["plan_s"] for o in np_] or [0]),
                  "max_plan_s_notplanned_clean": max([o["plan_s"] for o in np_ if o["clean3"]] or [0]),
                  "errs": sum(1 for o in out if o["err"])}))
