"""E591 launcher: big parts first on bobc. Generator (router/place/bigfirst.py) poses the 15 big parts, our placer
(E589 state0 settings) fills the rest, each layout is P0-checked; --route routes them.
Build (default, no routing): runs/e591/arms/bobc_matrix_clock/<FALS|C##>-state0/placed.kicad_pcb, runs/e591/plan.json:
  FALS = falsifier: the generator's output for the designer's arrangement (same shape, order, turns) with every pose
         snapped to the generator's 0.5 mm grid; designer poses are used for it only.
  C##  = candidates: all generator params (no designer data), each P0-legal one filled; rule: the 12 with the lowest
         placer HPWL (the placer's own wirelength after fill), ties by param order.
--route: FALS first at the board's fixed budget (route_s of the v10 row, ~810 s run), exits when opens > GATE (15);
else routes the candidates in rank order. Rows -> runs/e591/rows.jsonl (resumable).
usage: uv run python router/e591_launch.py [--route] [--n 12] [--jobs 3]"""
import argparse
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router import e589_launch as L  # noqa: E402
from router.place import bigfirst  # noqa: E402

L.OUT = ROOT / "runs/e591"
OUT = L.OUT
BOARD = L.BOARDS["bobc"]
SET = "state0"
GATE = 15


def hpwl(info):
    try:
        for line in (ROOT / info["dir"] / "placer.log").read_text().splitlines():
            if line.startswith("{") and '"hpwl"' in line:
                return json.loads(line)["hpwl"]
    except (OSError, ValueError):
        pass
    return None


def boxes_of(S):
    from router.place import pcb_ops
    d = pcb_ops.dump(str(S / "input.kicad_pcb"), str(S / "fixed.json"))
    bx = {}
    for p in d["parts"]:
        if p["ref"] in ("DS1", "U1"):
            bx[re.sub(r"\d+", "", p["ref"])] = p["var"][0]["box"]
    return bx


def build(n, jobs):
    S = L.V10 / BOARD / "place"
    bx = boxes_of(S)
    big = sorted(L.big_parts(S / "input.kicad_pcb", S / "fixed.json"))
    assert len(big) == 15, big
    dt, _ = L.designer_targets(BOARD, big)
    dw, dh = bigfirst.dims(bx["DS"], 0)
    cw, ch = bigfirst.dims(bx["U"], 270)
    off = dt["DS2"][0] - dt["U1"][0]
    sep = off - cw / 2 - dw / 2
    gap = (dt["DS3"][1] - dt["DS1"][1]) - max(dh, ch)
    centre = (sum(v[0] for v in dt.values()) / 15, (dt["DS1"][1] + dt["DS10"][1]) / 2)
    fp = bigfirst.falsifier_params((sep, gap))
    exact = bigfirst.unit_poses(bx, fp, centre, snap_grid=1e-6)
    fal = bigfirst.unit_poses(bx, fp, centre)
    shape_ok = all(abs(exact[r][0] - dt[r][0]) < 0.3 and abs(exact[r][1] - dt[r][1]) < 0.3 and exact[r][2] == dt[r][2]
                   for r in big)
    err = max(max(abs(fal[r][0] - dt[r][0]), abs(fal[r][1] - dt[r][1])) for r in big)
    res = {"board": BOARD, "setting": SET, "gate": GATE, "falsifier": {"params": fp, "centre": centre, "sep": sep,
           "gap": gap, "shape_reproduced": shape_ok, "max_snap_shift_mm": round(err, 3),
           "poses": {k: list(v) for k, v in fal.items()}}, "layouts": []}
    if not shape_ok:
        res["stop"] = "generator cannot produce the designer's display arrangement"
        (OUT / "plan.json").write_text(json.dumps(res, indent=1))
        print(json.dumps({"stop": res["stop"]}))
        return
    fi = L.build_layout(BOARD, "FALS", SET, fal)
    fi["route"] = fi["p0"]
    res["layouts"].append(fi)
    cps = bigfirst.candidates(bx)

    def one(i):
        return L.build_layout(BOARD, "C%03d" % i, SET, bigfirst.unit_poses(bx, cps[i]))
    with ThreadPoolExecutor(jobs) as ex:
        infos = list(ex.map(one, range(len(cps))))
    legal = []
    for i, inf in enumerate(infos):
        inf["params"] = cps[i]
        inf["hpwl"] = hpwl(inf)
        if inf["p0"] and inf.get("pin_exact") and inf["hpwl"] is not None:
            legal.append(inf)
    legal.sort(key=lambda r: (r["hpwl"], r["arm"]))
    # pick rule: best (lowest HPWL) layout per (axis, disp_rot, chip_rot, order); then the n lowest, at most n/2 per axis
    seen, per_axis = set(), {}
    for rank, inf in enumerate(legal):
        q = inf["params"]
        key = (q["axis"], q["disp_rot"], q["chip_rot"], q["order"])
        inf["rank"] = rank
        inf["route"] = False
        if key in seen or per_axis.get(q["axis"], 0) >= n // 2 or sum(per_axis.values()) >= n:
            continue
        seen.add(key)
        per_axis[q["axis"]] = per_axis.get(q["axis"], 0) + 1
        inf["route"] = True
    res["layouts"] += legal
    res["n_generated"] = len(cps)
    res["n_p0_ok"] = len(legal)
    (OUT / "plan.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({"falsifier_p0": fi["p0"], "shape_reproduced": shape_ok, "snap_shift_mm": round(err, 3),
                      "generated": len(cps), "p0_ok": len(legal), "routed": sum(1 for x in legal if x["route"]),
                      "hpwl_top": [round(x["hpwl"]) for x in legal if x["route"]]}))


def route():
    plan = json.load(open(OUT / "plan.json"))
    if plan.get("stop"):
        sys.exit("plan says stop: " + plan["stop"])
    import os
    os.environ["PCB_STAGES"] = "1"
    rows_f = OUT / "rows.jsonl"
    rows = [json.loads(x) for x in open(rows_f)] if rows_f.is_file() else []
    done = {r["arm"] for r in rows}
    for info in plan["layouts"]:
        if info["arm"] in done or not info.get("route"):
            continue
        row = L.route_one(info)
        row["falsifier"] = info["arm"] == "FALS"
        with open(rows_f, "a") as f:
            f.write(json.dumps(row) + "\n")
        if info["arm"] == "FALS":
            if row["opens"] is None or row["opens"] > plan["gate"]:
                print("GATE: falsifier %s opens > %d: stop (the search space cannot hold the answer)"
                      % (row["opens"], plan["gate"]))
                sys.exit(3)


def x3_info(arms, settings):
    """x3 mode: fills of the chosen candidates under several placer settings. Output under runs/e591/x3/."""
    x3 = ROOT / "runs/e591/x3"
    L.OUT = x3
    S = L.V10 / BOARD / "place"
    bx = boxes_of(S)
    cps = bigfirst.candidates(bx)
    ref = L.poses((ROOT / "runs/e591/arms" / BOARD / "C009-state0/placed.kicad_pcb").read_text())
    infos = []
    for a in arms:
        i = int(a[1:])
        for st in settings:
            inf = L.build_layout(BOARD, a, st, bigfirst.unit_poses(bx, cps[i]))
            got = L.poses((ROOT / inf["dir"] / "placed.kicad_pcb").read_text()) if inf["p0"] else {}
            inf["moved_vs_C009_state0"] = sum(1 for k, v in got.items() if k in ref and (
                abs(v[0] - ref[k][0]) > 1e-3 or abs(v[1] - ref[k][1]) > 1e-3))
            inf["route"] = inf["p0"]
            infos.append(inf)
            print(json.dumps({k: inf[k] for k in ("arm", "setting", "p0", "moved_vs_C009_state0")}))
    (x3 / "plan.json").write_text(json.dumps({"layouts": infos}, indent=1))


def route_x3():
    import os
    os.environ["PCB_STAGES"] = "1"
    L.OUT = ROOT / "runs/e591/x3"
    plan = json.load(open(L.OUT / "plan.json"))
    rows_f = L.OUT / "rows.jsonl"
    done = {(r["arm"], r["setting"]) for r in map(json.loads, open(rows_f))} if rows_f.is_file() else set()
    for info in plan["layouts"]:
        if (info["arm"], info["setting"]) in done:
            continue
        if not info["route"]:   # a P0 fail counts as a row > 35
            row = {"board": BOARD, "arm": info["arm"], "setting": info["setting"], "opens": None, "P0": False}
        else:
            row = L.route_one(info)
        with open(rows_f, "a") as f:
            f.write(json.dumps(row) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arms", default="", help="x3 mode: candidates to fill/route, e.g. C009,C008")
    ap.add_argument("--settings", default="state0,spread0,ch0.7")
    ap.add_argument("--no-fals", action="store_true", help="x3 mode (implied by --arms)")
    ap.add_argument("--route", action="store_true")
    ap.add_argument("--n", type=int, default=12)
    ap.add_argument("--jobs", type=int, default=3)
    a = ap.parse_args()
    if a.arms:
        (ROOT / "runs/e591/x3").mkdir(parents=True, exist_ok=True)
        if a.route:
            route_x3()
        else:
            x3_info(a.arms.split(","), a.settings.split(","))
        return
    OUT.mkdir(parents=True, exist_ok=True)
    route() if a.route else build(a.n, a.jobs)


if __name__ == "__main__":
    main()
