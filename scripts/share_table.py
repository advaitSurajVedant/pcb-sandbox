"""pcb-0lqp step 1 (b): place-v2 boards, placer flag off vs on (--share-w values); no routing. Informational.
usage: share_table.py OUT.json [--w 2 4] [--budget 60] [--limit N]"""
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


def metrics(board, req, inp):
    r = subprocess.run(["/usr/bin/python3", str(R / "scripts/_conn_metrics_pcbnew.py"), str(board), str(req), str(inp)],
                       capture_output=True, text=True)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        return {"error": (r.stderr or r.stdout)[-200:]}


def one(args):
    bid, w, budget, tmp = args
    d = R / "data/boards/placement" / bid
    req = R / "eval/suites/rs/place-v2-rs" / bid / "input.required.json"
    out = Path(tmp) / f"{bid}_{w}.kicad_pcb"
    try:
        s = placer.place(str(d / "input.kicad_pcb"), str(d / "fixed.json"), str(out), budget_s=budget,
                         required=str(req), share_w=w)
    except Exception as e:  # NoRoom etc.
        return bid, w, {"ok": False, "error": str(e)[:160]}
    m = metrics(out, req, d / "input.kicad_pcb")
    m.update(ok=s.get("ok"), hpwl=s.get("hpwl"), seconds=s.get("seconds"))
    return bid, w, m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--w", type=float, nargs="*", default=[2.0, 4.0])
    ap.add_argument("--budget", type=float, default=60.0)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    ids = sorted(p.parent.name for p in (R / "eval/suites/rs/place-v2-rs").glob("*/input.required.json"))
    ids = [i for i in ids if (R / "data/boards/placement" / i / "fixed.json").exists()]
    if a.limit:
        ids = ids[:a.limit]
    res = {i: {} for i in ids}
    with tempfile.TemporaryDirectory() as tmp:
        jobs = [(i, w, a.budget, tmp) for i in ids for w in [1.0] + a.w]
        with ThreadPoolExecutor(8) as ex:
            for bid, w, m in ex.map(one, jobs):
                res[bid]["off" if w == 1.0 else f"w{w:g}"] = m
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    json.dump({"boards": res, "ids": len(ids)}, open(a.out, "w"), indent=1)
    keys = ["off"] + [f"w{w:g}" for w in a.w]
    for k in keys:
        rows = [res[i].get(k, {}) for i in ids]
        ok = [r for r in rows if "len_mm" in r]
        print(k, "boards", len(ok), "len", round(sum(r["len_mm"] for r in ok)), "cross", sum(r["cross"] for r in ok),
              "new_ov", sum(r["new_overlaps"] for r in ok), "outside", sum(r["outside"] for r in ok))


main()
