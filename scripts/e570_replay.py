"""E570: replay own_finisher.finish (r1 and r4) on the final v73 P8000 boards t1-t3. Writes runs/builder/e570/replay.json.
usage: uv run python scripts/e570_replay.py"""
import glob, json, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, R)
from router.finish import own_finisher as OF  # noqa: E402
res = {}
for r in ("t1", "t2", "t3"):
    d = glob.glob(f"{R}/runs/eval/fr-keepout@v73-e14-{r}/*/*P8000*/s0")[0]
    for r4 in (False, True):
        od = f"{R}/runs/builder/e570/{r}-r4{int(r4)}"
        try:
            i = OF.finish(d + "/routed.kicad_pcb", d + "/input.kicad_pcb", od, rounds=1, budget_s=300, r4=r4)
        except Exception as e:  # noqa: BLE001
            i = {"error": f"{type(e).__name__}: {e}"[:200]}
        res[f"{r}-r4={r4}"] = i
        print(r, r4, json.dumps({k: i.get(k) for k in ("opens_before", "n_opens", "kept", "opens_after", "new_shorts", "new_drc", "new_types", "seconds", "error")}))
json.dump(res, open(f"{R}/runs/builder/e570/replay.json", "w"), indent=1)
