"""pcb-ffau step 1: place-v2 boards, placer --slot-swap off vs on; no routing. Informational.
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

T = ["bee-light-measurement-matrix_bee-light-measurement-matrix", "fan_controller_fan_controller",
     "Mini-Ultra-8-MHz_RS-MINI-ULTRA-8M"]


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
        s = placer.place(str(d / "input.kicad_pcb"), str(d / "fixed.json"), str(out), budget_s=budget, slot_swap=on)
    except Exception as e:
        return bid, on, {"ok": False, "error": str(e)[:160]}
    m = metrics(out, req, d / "input.kicad_pcb")
    m.update(ok=s.get("ok"), hpwl=s.get("hpwl"), swaps=s.get("swaps", 0), seconds=s.get("seconds"))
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
    both = [i for i in ids if "len_mm" in res[i].get("off", {}) and "len_mm" in res[i].get("on", {})]
    tot = {k: [round(sum(res[i][k][f] for i in both), 1) for f in ("len_mm", "cross", "outside")] for k in ("off", "on")}
    tb = [i for i in both if any(i == t or i.endswith(t) for t in T)]
    better = sum(1 for i in tb if res[i]["on"]["cross"] < res[i]["off"]["cross"])
    summ = {"boards": len(ids), "compared": len(both), "totals_len_cross_outside": tot, "targets": len(tb),
            "targets_fewer_cross": better, "swaps": sum(res[i]["on"].get("swaps", 0) for i in both),
            "outside_worse": [i for i in both if res[i]["on"]["outside"] > res[i]["off"]["outside"]]}
    summ["rule_says_route"] = bool(better >= 2 and tot["on"][0] <= tot["off"][0] and not summ["outside_worse"])
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    json.dump({"summary": summ, "boards": res}, open(a.out, "w"), indent=1)
    print(json.dumps(summ))


main()
