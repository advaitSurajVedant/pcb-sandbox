"""E076 check (b): traffic planner on the 17 hard dev-v2 boards, with vs without the corridor prior.

  /usr/bin/python3 scripts/e076_check_b.py prep [names...]   needs pcbnew: model + v40 opens -> runs/builder/e076/b/<name>.m.json
  uv run python scripts/e076_check_b.py run TAG [--w 1.0] [names...]   plan without / with prior (runs/builder/e076/train/TAG/model.pt)
                                                           -> runs/builder/e076/b/<name>.<TAG>.json + runs/builder/e076/b/summary_<TAG>.json
Per board: overfull edges left, opens (connections Router v40 left open) that got room on the plan (path with no overfull edge),
plan seconds, prior seconds. Informational numbers only; the Referee job (check c) is the one that counts.
"""
import json
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, "scripts")
OUT = Path("runs/builder/e076/b")


def prep(names):
    from e074_plan_table import boards, OUT as O74
    from router.bundle_finish.finish import drc, opens
    from router.plan.extract import extract
    for st, name, inp, routed in boards():
        if names and name not in names:
            continue
        dj = O74 / f"{name}.drc.json"
        if not dj.exists():
            json.dump(drc(routed), open(dj, "w"))
        ops = opens(json.load(open(dj)))
        m = extract(inp)
        ops = [dict(net=n, a=[a["pos"]["x"], a["pos"]["y"]], b=[b["pos"]["x"], b["pos"]["y"]]) for n, a, b in ops]
        json.dump(dict(set=st, board=name, m=m, opens=ops), open(OUT / f"{name}.m.json", "w"))
        print(name, len(m["conns"]), "conns", len(ops), "opens")


def room(m, p, ops):
    over = set(tuple(e) for e in p["overfull"])
    got = 0
    for o in ops:
        best, bd = None, 1e9
        for i, c in enumerate(m["conns"]):
            if c["net"] != o["net"]:
                continue
            ca, cb = (c["a"]["x"], c["a"]["y"]), (c["b"]["x"], c["b"]["y"])
            d = min(math.dist(o["a"], ca) + math.dist(o["b"], cb), math.dist(o["a"], cb) + math.dist(o["b"], ca))
            if d < bd:
                best, bd = i, d
        if best is None:
            continue
        ch = p["conn_chunk"][best]
        if ch is None:
            got += 1
        elif p["paths"][ch] is not None and not any(tuple(e) in over for e in p["paths"][ch]):
            got += 1
    return got


def run(tag, w, names):
    from router.learn.corridor.prior import Prior
    from router.plan.traffic import plan
    pr = Prior(f"runs/builder/e076/train/{tag}/model.pt")
    rows = []
    for f in sorted(OUT.glob("*.m.json")):
        d = json.load(open(f))
        if names and d["board"] not in names:
            continue
        m, ops = d["m"], d["opens"]
        r = dict(board=d["board"], set=d["set"], opens=len(ops), conns=len(m["conns"]))
        for mode in ("base", "prior"):
            t = time.monotonic()
            tp = [0.0]

            def hook(m_, g_, ch_):
                t1 = time.monotonic()
                o = pr.chunk_pen(m_, g_, ch_, w)
                tp[0] = time.monotonic() - t1
                return o
            p = plan(m, 60.0, prior=hook if mode == "prior" else None)
            r[mode] = dict(overfull=len(p["overfull"]), room=room(m, p, ops), unrouted=p["unrouted"], rounds=p["rounds"],
                           seconds=round(time.monotonic() - t, 1), prior_s=round(tp[0], 1))
        json.dump(r, open(OUT / f"{d['board']}.{tag}.json", "w"))
        rows.append(r)
        print(json.dumps(r))
    json.dump(rows, open(OUT / f"summary_{tag}.json", "w"), indent=1)
    print(json.dumps(dict(boards=len(rows), **{k: dict(overfull=sum(r[k]["overfull"] for r in rows),
                                                      room=sum(r[k]["room"] for r in rows)) for k in ("base", "prior")})))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    a = sys.argv[1:]
    if a[0] == "prep":
        prep(a[1:])
    else:
        w = 1.0
        if "--w" in a:
            i = a.index("--w")
            w = float(a[i + 1])
            del a[i:i + 2]
        run(a[1], w, a[2:])
