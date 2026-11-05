"""E369 step 3: router-known pick score own_sbs (no designer copper) vs kept_mm on the kept lays. Offline."""
import importlib.util
import json
import sys
from multiprocessing import Pool
from pathlib import Path

R = Path("/home/advait/pcb-sandbox")
spec = importlib.util.spec_from_file_location("autopsy", R / "tools/autopsy.py")
A = importlib.util.module_from_spec(spec)
sys.modules["autopsy"] = A
spec.loader.exec_module(A)


def own_sbs(args):
    key, lay, inp = args
    try:
        bi = A.parse_board(Path(inp))
        seg = A.ratsnest(bi, max_pads=5000)
        bundles = A.find_bundles(bi, inp, seg)
        b = A.parse_board(Path(lay))
        by = A._segs_by_net(b)
        tot = 0.0
        for bd in bundles:
            n = bd["nets"]
            pp = min(bd["pitch_a"], bd["pitch_b"])
            tot += sum(A._side_by_side(by.get(n[i]), by.get(n[i + 1]), pitch=pp) for i in range(len(n) - 1))
        return key, round(tot, 1)
    except Exception as e:  # noqa: BLE001
        return key, "ERR " + type(e).__name__ + " " + str(e)[:100]


def main():
    jobs, lab = [], {}
    w5 = R / "runs/builder/e365/work_root/work"
    for line in open(R / "runs/builder/e365/rows.jsonl"):
        r = json.loads(line)
        if r["status"] != "ok" or "kept_mm" not in r:
            continue
        k = (r["board"], int(r["arm"][1:]))
        lab[k] = (r["kept_mm"], r["laid_mm"])
        d = w5 / r["board"] / r["arm"]
        jobs.append((k, str(d / "lay.kicad_pcb"), str(d / "input.kicad_pcb")))
    w9 = R / "runs/builder/e369/work_root/work"
    for line in open(R / "runs/builder/e369/rows.jsonl"):
        r = json.loads(line)
        if r["arm"] != "B4" or not r.get("variants"):
            continue
        d = w9 / r["board"] / "B4"
        for i, v in enumerate(r["variants"]):
            k = ("E369:" + r["board"], i)
            lab[k] = (v["kept"], v["laid"])
            jobs.append((k, str(d / ("lay.kicad_pcb.v" + str(i))), str(d / "input.kicad_pcb")))
    with Pool(7) as p:
        res = dict(p.imap_unordered(own_sbs, jobs, chunksize=1))
    out = {k[0] + "|" + str(k[1]): [lab[k][0], lab[k][1], res[k]] for k in lab if k in res}
    json.dump(out, open(R / "runs/builder/e369/s3_scores.json", "w"))
    print("done", len(res), "errors", sum(1 for v in res.values() if isinstance(v, str)))


if __name__ == "__main__":
    main()
