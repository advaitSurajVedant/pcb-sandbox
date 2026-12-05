"""E571: replay own_finisher.finish (round 1) on every stored v73 board, hole clearance off vs on.
Writes runs/builder/e571/replay[-sub].json. usage: uv run python scripts/e571_replay.py [name-substring]"""
import glob, json, os, sys, time
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, R)
from router.finish import own_finisher as OF  # noqa: E402
MF = OF.MF
sub = sys.argv[1] if len(sys.argv) > 1 else ""
dirs = sorted(d for d in glob.glob(f"{R}/runs/eval/fr-keepout@v73-e14-*/*/*/s0") if sub in d)
os.makedirs(f"{R}/runs/builder/e571", exist_ok=True)
res = {}
KEYS = ("opens_before", "n_opens", "kept", "opens_after", "new_shorts", "new_drc", "new_types", "error")
for d in dirs:
    run = d.split("@v73-e14-")[1].split("/")[0]
    name = d.split("/")[-2].split("__")[-1]
    row = {}
    for on in (False, True):
        MF.HOLE_CLR = on
        od = f"{R}/runs/builder/e571/{run}-{name}-{int(on)}"
        t = time.time()
        try:
            i = OF.finish(d + "/routed.kicad_pcb", d + "/input.kicad_pcb", od, rounds=1, budget_s=240)
            row[int(on)] = {k: i.get(k) for k in KEYS}
        except Exception as e:  # noqa: BLE001
            row[int(on)] = {"error": f"{type(e).__name__}: {e}"[:200]}
        row[int(on)]["s"] = round(time.time() - t)
    res[f"{run}/{name}"] = row
    print(run, name, json.dumps({k: [row[k].get("n_opens"), row[k].get("kept"), row[k].get("opens_after"), row[k].get("new_types"), row[k].get("error")] for k in row}), flush=True)
    json.dump(res, open(f"{R}/runs/builder/e571/replay{'-' + sub if sub else ''}.json", "w"), indent=1)
