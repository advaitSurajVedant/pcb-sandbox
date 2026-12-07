"""E597 launcher: re-place on failure. Measurement only; one process, resumable (rows already in rows.jsonl are skipped).
Per board (USB-C screen adapter, FlashProgrammer):
  1. rank: gated big-part spots (runs/e597/tableB_gate.json ok_ids, layouts runs/e597/arms/<board>/C###-state0), nearest to the
     designer's big-part poses first; FlashProgrammer keeps 12 spread over that ranking. Fixed before any route:
     runs/e597loop/rank.json.
  2. phase "free": our placer's layout (FREE-state0, same placer command as E596 = router.e589_launch.build_layout, incl.
     --copper-contact) routed x3.
  3. phase "sel": each ranked spot routed x1.
  4. phase "conf": the first 3 spots (rank order) clean at "sel" are routed 3 more times each, fresh.
Router: data/e575_pin_v74.json (fr-keepout-v74), budget_s of the board's v10 row, seed 0, serial.
rows.jsonl: {board, arm, run, phase, opens, shorts, drc, route_s, layout_sha, ...}.
usage: uv run python router/e597_loop_launch.py [--out runs/e597loop] [--boards usb,fp] [--max-spots N] [--budget-s S]"""
import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router import e589_launch as L  # noqa: E402

BOARDS = {"usb": "kitspace_USB-C-Screen-Adapter-LDR6023SS", "fp": "FlashProgrammer_flash_programmer"}
GATE = ROOT / "runs/e597/tableB_gate.json"
ARMS = ROOT / "runs/e597/arms"
FP_KEEP = 12
CONF_MAX = 3
CONF_RUNS = 3
FREE_RUNS = 3


def sha(p):
    return hashlib.sha1(Path(p).read_bytes()).hexdigest()[:12]


def rank_board(board):
    """[(id, distance_mm)] nearest-designer first; sum over the chain's big parts of the offset to the designer's pose."""
    from router.place import bigfirst_any as G, pcb_ops
    S = L.V10 / board / "place"
    d = pcb_ops.dump(str(S / "input.kicad_pcb"), str(S / "fixed.json"))
    big = sorted(G.chain(d)["big"])
    dp = L.poses((ROOT / "data/boards/placement" / board / "reference.kicad_pcb").read_text())
    ids = json.load(open(GATE))[board]["ok_ids"]
    out = []
    for i in ids:
        pl = L.poses((ARMS / board / ("C%03d-state0" % i) / "placed.kicad_pcb").read_text())
        dist = 0.0
        for r in big:
            if r in pl and r in dp:
                dist += ((pl[r][0] - dp[r][0]) ** 2 + (pl[r][1] - dp[r][1]) ** 2) ** 0.5
        out.append((i, round(dist, 2)))
    out.sort(key=lambda t: (t[1], t[0]))
    return out


def make_rank(out):
    f = out / "rank.json"
    if f.is_file():
        return json.load(open(f))
    rk = {}
    for key, board in BOARDS.items():
        r = rank_board(board)
        if len(r) > FP_KEEP and key == "fp":   # spread over the ranking (even quantiles), rank order kept
            r = [r[round(k * (len(r) - 1) / (FP_KEEP - 1))] for k in range(FP_KEEP)]
        rk[board] = [{"id": i, "arm": "C%03d" % i, "dist_mm": dm} for i, dm in r]
    f.write_text(json.dumps(rk, indent=1))
    return rk


def route(board, arm, run, layout_dir, phase, out, budget_s):
    from eval import e2e
    S = L.V10 / board / "place"
    row10 = next(json.loads(l) for l in open(L.V10 / "rows.jsonl") if json.loads(l)["board"] == board)
    pin = json.load(open(L.PIN_FILE))
    pin = {k: pin[k] for k in e2e.PIN_KEYS}
    pin["budget_s"] = budget_s or row10["budget_s"]["route_s"]
    pin["seed"] = 0
    placed_src = Path(layout_dir) / "placed.kicad_pcb"
    work = out / "out" / board / ("%s-r%d" % (arm, run))
    placed = e2e.copy_board(placed_src, work / "in" / "placed.kicad_pcb")
    e2e.input_rules(S / "input.kicad_pcb", placed)
    t0 = time.time()
    row = e2e.score(S / "input.kicad_pcb", S / "fixed.json", placed, work, pin)
    t = row.get("tiers") or {}
    d = t.get("detail") or {}
    res = {"board": board, "arm": arm, "run": run, "phase": phase, "opens": d.get("unconnected_legal"),
           "required": d.get("required"), "shorts": t.get("T1_shorts"), "drc": t.get("T3_drc_errors"),
           "route_s": round(time.time() - t0), "layout_sha": sha(placed_src), "router": "fr-keepout-v74",
           "budget_s": pin["budget_s"], "done": time.strftime("%Y-%m-%dT%H:%M:%S"), "causes": None}
    try:
        import importlib.util
        sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
        m = importlib.util.module_from_spec(sp)
        sys.modules["autopsy"] = m
        sp.loader.exec_module(m)
        res["causes"] = m.autopsy(str(work / "routed.kicad_pcb"), str(S / "input.kicad_pcb")).get("classes")
    except Exception as ex:  # informational
        res["causes_err"] = str(ex)[:120]
    return res


def clean(r):
    return r["opens"] == 0 and not r["shorts"] and not r["drc"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="runs/e597loop")
    ap.add_argument("--boards", default="usb,fp")
    ap.add_argument("--max-spots", type=int, default=0, help="dry run: first N ranked spots per board")
    ap.add_argument("--free-runs", type=int, default=FREE_RUNS)
    ap.add_argument("--conf-runs", type=int, default=CONF_RUNS)
    ap.add_argument("--budget-s", type=int, default=0, help="dry run: override route budget")
    a = ap.parse_args()
    out = ROOT / a.out
    out.mkdir(parents=True, exist_ok=True)
    L.OUT = out
    os.environ["PCB_STAGES"] = "1"
    rk = make_rank(out)
    rows_f = out / "rows.jsonl"
    rows = [json.loads(l) for l in open(rows_f)] if rows_f.is_file() else []
    done = {(r["board"], r["arm"], r["run"]) for r in rows}

    def go(board, arm, run, ldir, phase):
        if (board, arm, run) in done:
            return next(r for r in rows if (r["board"], r["arm"], r["run"]) == (board, arm, run))
        r = route(board, arm, run, ldir, phase, out, a.budget_s)
        with open(rows_f, "a") as f:
            f.write(json.dumps(r) + "\n")
        rows.append(r)
        done.add((board, arm, run))
        print(json.dumps({k: r[k] for k in ("board", "arm", "run", "phase", "opens", "shorts", "drc", "route_s")}), flush=True)
        return r

    for key in a.boards.split(","):
        board = BOARDS[key]
        fdir = out / "arms" / board / "FREE-state0"
        if not (fdir / "placed.kicad_pcb").is_file():
            info = L.build_layout(board, "FREE", "state0", {})
            if not info.get("p0"):
                print("FREE layout failed P0", board)
                continue
        spots = rk[board][:a.max_spots] if a.max_spots else rk[board]
        for run in range(a.free_runs):
            go(board, "FREE", run, fdir, "free")
        sel = {}
        for s in spots:
            sel[s["arm"]] = go(board, s["arm"], 0, ARMS / board / (s["arm"] + "-state0"), "sel")
        picked = [s for s in spots if clean(sel[s["arm"]])][:CONF_MAX]
        for s in picked:
            for run in range(1, a.conf_runs + 1):
                go(board, s["arm"], run, ARMS / board / (s["arm"] + "-state0"), "conf")
    print(json.dumps({"rows": len(rows)}))


if __name__ == "__main__":
    main()
