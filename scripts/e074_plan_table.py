"""E074 step 1 (informational). Driver:  /usr/bin/python3 scripts/e074_plan_table.py all [jobs]
Worker: /usr/bin/python3 scripts/e074_plan_table.py one SET NAME INPUT ROUTED  -> runs/builder/e074/<NAME>.json
Merge:  /usr/bin/python3 scripts/e074_plan_table.py merge  -> runs/builder/e074/plan.json + one summary line."""
import glob
import json
import math
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, ".")
OUT = Path("runs/builder/e074")
A = ["clock_cb2", "LED_port-status", "TMC261-stepstick", "bobc_matrix_clock", "kitspace_Driverino-Shield",
     "kitspace_120-channel-test-board"]
RB = "runs/eval/fr-keepout@v40-e11-r1/dev-v2-rs2"


def boards():
    out = []
    for n in A:
        d = glob.glob(f"runs/suites/place-v2-rs2/{n}*/reference.kicad_pcb")
        r = glob.glob(f"runs/eval/e071-refroute4/place-v2-rs2/{n}*/routed.kicad_pcb")
        out.append(("A", n, d[0], r[0]))
    s = json.load(open(f"{RB}/summary.json"))
    for r in s["rows"]:
        if not r["tiers"].get("clean_pass"):
            n = r["board"]
            out.append(("B", n, f"{RB}/{n}/s0/input.kicad_pcb", f"{RB}/{n}/s0/routed.kicad_pcb"))
    return out


def one(st, name, inp, routed):
    from router.bundle_finish.finish import drc, opens
    from router.plan.extract import extract
    from router.plan.traffic import plan, tile_of
    res = dict(set=st, board=name, input=inp)
    try:
        dj = OUT / f"{name}.drc.json"
        if not dj.exists():
            json.dump(drc(routed), open(dj, "w"))
        ops = opens(json.load(open(dj)))
        m = extract(inp)
        p = plan(m, 60.0)
    except Exception as e:  # noqa: BLE001
        res["error"] = repr(e)[:300]
        json.dump(res, open(OUT / f"{name}.json", "w"))
        return
    over = set(p["overfull"])
    rows = []
    for net, ia, ib in ops:
        pa, pb = (ia["pos"]["x"], ia["pos"]["y"]), (ib["pos"]["x"], ib["pos"]["y"])
        best, bd = None, 1e9
        for i, c in enumerate(m["conns"]):
            if c["net"] != net:
                continue
            ca, cb = (c["a"]["x"], c["a"]["y"]), (c["b"]["x"], c["b"]["y"])
            d = min(math.dist(pa, ca) + math.dist(pb, cb), math.dist(pa, cb) + math.dist(pb, ca))
            if d < bd:
                best, bd = i, d
        if best is None:
            rows.append(dict(net=net, room=False, why="net not planned" + (" (zone net)" if net in m["zone_nets"] else "")))
            continue
        ch = p["conn_chunk"][best]
        if ch is None:
            rows.append(dict(net=net, room=True, why="local to one part"))
            continue
        path = p["paths"][ch]
        if path is None:
            rows.append(dict(net=net, room=False, why="no path"))
            continue
        bad = [list(e) for e in path if tuple(e) in over]
        rows.append(dict(net=net, room=not bad, why=f"{len(bad)} overfull edges on path" if bad else "clear path",
                         k=p["chunks"][ch]["k"]))
    res.update(nconns=len(m["conns"]), nchunks=len(p["chunks"]), tracks_in_input=m["tracks"], grid=p["grid"],
               rounds=p["rounds"], overfull_left=len(over), unrouted_chunks=p["unrouted"], seconds=p["seconds"],
               n_opens=len(ops), opens=rows, board_all_room=bool(rows) and all(r["room"] for r in rows),
               zero_cap_frac=round(float((p["grid_obj"]["capE"] == 0).mean()), 2))
    json.dump(res, open(OUT / f"{name}.json", "w"))
    print(json.dumps({k: res[k] for k in ("board", "n_opens", "board_all_room", "overfull_left", "rounds", "seconds")}))


def merge():
    rows = [json.load(open(f)) for f in sorted(glob.glob(str(OUT / "*.json"))) if not f.endswith(("drc.json", "plan.json"))]
    json.dump(rows, open(OUT / "plan.json", "w"), indent=1)
    s = {}
    for st in "AB":
        rs = [r for r in rows if r["set"] == st]
        s[st] = dict(boards=len(rs), all_room=sum(1 for r in rs if r.get("board_all_room")),
                     errors=[r["board"] for r in rs if "error" in r],
                     overfull_free=sum(1 for r in rs if r.get("overfull_left") == 0))
    print(json.dumps(s))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    if sys.argv[1] == "one":
        one(*sys.argv[2:6])
    elif sys.argv[1] == "merge":
        merge()
    else:
        jobs = int(sys.argv[2]) if len(sys.argv) > 2 else 8
        procs = []
        for b in boards():
            procs.append(subprocess.Popen(["/usr/bin/python3", __file__, "one", *b], stdout=subprocess.PIPE, text=True))
            if len(procs) >= jobs:
                procs.pop(0).wait()
        for p in procs:
            p.wait()
        merge()
