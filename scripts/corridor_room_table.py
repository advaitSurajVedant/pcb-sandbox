"""pcb-80j5 step 1: place-v2 boards, placer --corridor-room off vs on; no routing. Informational.
usage: swap_table.py OUT.json [--budget 60] [--limit N]"""
import argparse
import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
from router.place import placer  # noqa: E402

T = ["shutter", "DasBlinkinput", "NavigationThing", "ThinkerShield", "bee-light-measurement-matrix", "clock_cb2",
     "fan_controller"]
CLEAN = ["NRC2016", "wavegen", "bypass_crossmix", "filament_extruder", "iCE40-IO"]


def metrics(board, req, inp):
    r = subprocess.run(["/usr/bin/python3", str(R / "scripts/_conn_metrics_pcbnew.py"), str(board), str(req), str(inp)],
                       capture_output=True, text=True)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        return {"error": (r.stderr or r.stdout)[-200:]}


def one(args):
    bid, on, budget, tmp = args
    d = R / "data/boards/placement" / bid
    req = R / "eval/suites/rs/place-v2-rs" / bid / "input.required.json"
    out = Path(tmp) / f"{bid}_{int(on)}.kicad_pcb"
    try:
        s = placer.place(str(d / "input.kicad_pcb"), str(d / "fixed.json"), str(out), budget_s=budget, required=str(req), corridor_room=on, corridor_stats=True)
    except Exception as e:
        return bid, on, {"ok": False, "error": str(e)[:160]}
    m = metrics(out, req, d / "input.kicad_pcb")
    m.update(ok=s.get("ok"), hpwl=s.get("hpwl"), corridor=s.get("corridor"), seconds=s.get("seconds"))
    return bid, on, m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--budget", type=float, default=60.0)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    ids = sorted(p.parent.name for p in (R / "eval/suites/rs/place-v2-rs").glob("*/input.required.json"))
    ids = [i for i in ids if (R / "data/boards/placement" / i / "fixed.json").exists()]
    if a.limit:
        ids = ids[:a.limit]
    res = {i: {} for i in ids}
    with tempfile.TemporaryDirectory() as tmp:
        jobs = [(i, on, a.budget, tmp) for i in ids for on in (False, True)]
        with ThreadPoolExecutor(8) as ex:
            for bid, on, m in ex.map(one, jobs):
                res[bid]["on" if on else "off"] = m
    def isT(i, L):
        return any(i == t or i.startswith(t + "_") for t in L)
    both = [i for i in ids if "len_mm" in res[i].get("off", {}) and "len_mm" in res[i].get("on", {})]

    def corr(i, k):
        return (res[i][k].get("corridor") or {}).get("placed_after", 0)
    tb = [i for i in both if isT(i, T)]
    good = [i for i in tb if corr(i, "on") > corr(i, "off") and res[i]["on"]["len_mm"] <= 1.02 * res[i]["off"]["len_mm"]]
    cl = [i for i in both if isT(i, CLEAN)]
    clean_worse = [i for i in cl if corr(i, "on") < corr(i, "off")]
    changed = [i for i in both if res[i]["on"].get("corridor", {}).get("moves", 0)]
    summ = {"boards": len(ids), "compared": len(both), "targets": len(tb), "targets_more_corridors": good,
            "clean_set": len(cl), "clean_fewer_corridors": clean_worse, "boards_changed": changed,
            "corridors_off": sum(corr(i, "off") for i in both), "corridors_on": sum(corr(i, "on") for i in both),
            "outside_worse": [i for i in both if res[i]["on"]["outside"] > res[i]["off"]["outside"]]}
    summ["rule_says_route"] = bool(len(good) >= 2 and not clean_worse)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    json.dump({"summary": summ, "boards": res}, open(a.out, "w"), indent=1)
    print(json.dumps(summ)[:1500])


main()
