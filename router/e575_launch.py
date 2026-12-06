"""E575 step 2 launcher: kept place-v2-rs2 layouts (joint-search-v5 e12, copper-free placed boards, runs/e575/boards.json)
routed by A = fr-keepout v40 and B = fr-keepout v74, each at the board's e14 inner budget (eval/budget route_s), 2 runs.
EQUAL LOAD: v40 jobs 2 at a time, v74 jobs 1 at a time (v74 runs two router processes): never more than 2 at once.
Scored with eval.e2e.score (legal opens, DRC, shorts, clean). Resumable: a done job id in out/rows.jsonl is skipped.
Default = dry run (job count, ETA). --go launches (only after the lead's go). Arm C (v74 at the router set's budget) is
dropped: the router set uses the same rule on the same required count, so its budget is identical (runs/e575/budget.md).
usage: uv run python router/e575_launch.py [--go] [--arms A,B] [--runs 2] [--only BOARD,...]"""
import argparse
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "runs/e575/out"
V5 = ROOT / "runs/eval/joint-search-v5-place-v2-rs2-e12-pin40-r1/place-v2-rs2"
V9 = ROOT / "runs/eval/joint-search-v9-place-v2-rs2-e14-pin40-r1/place-v2-rs2/rows.jsonl"
STORED_PIN = json.loads(open(V5 / "rows.jsonl").readline())["inner_router"]
OVERHEAD_S = 60.0  # keepout/DRC/scoring per job (estimate)
V74_CMD = ["uv", "run", "python", "-m", "router.fr_keepout.v74", "{input}", "{output}", "{budget_s}", "{seed}",
           "--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup",
           "--grid-legal", "--dangling-clean", "--power-pour-after", "--retry-left"]


def jobs(arms, runs, only):
    boards = json.load(open(ROOT / "runs/e575/boards.json"))
    done = set()
    if (OUT / "rows.jsonl").is_file():
        done = {json.loads(line)["job"] for line in open(OUT / "rows.jsonl")}
    out = []
    for arm in arms:
        for k in range(1, runs + 1):
            for b, v in boards.items():
                if only and b not in only:
                    continue
                jid = f"{arm}/r{k}/{b}"
                if jid not in done:
                    out.append({"job": jid, "arm": arm, "run": k, "board": b, "budget_s": v["route_s_e14"]})
    return out


def eta_h(js, walls):
    par = {"A": 2, "B": 1}
    tot = {"A": 0.0, "B": 0.0}
    for j in js:
        tot[j["arm"]] += walls.get(j["board"], j["budget_s"]) * (1.0 if j["arm"] == "A" else 1.1) + OVERHEAD_S
    return {a: round(tot[a] / par[a] / 3600, 2) for a in tot}  # arms run one after the other


def run_job(j):
    from eval import e2e
    b = j["board"]
    src = V5 / b
    work = OUT / j["arm"] / f"r{j['run']}" / b
    # Arm A = the pin the stored v5 e12 run used (fr-keepout v40 + 7 switches, commit tree da9944fc), NOT
    # e2e.INNER_ROUTER (v21 plain default: run 1 arm A used that by mistake, so run 1 A is not v40).
    pin = {k: STORED_PIN[k] for k in e2e.PIN_KEYS}
    pin["budget_s"] = j["budget_s"]
    route_fn = None
    if j["arm"] == "B":
        def route_b(placed, wk, p):
            inp, out = e2e.copy_board(Path(placed), wk / "placed.kicad_pcb"), wk / "routed.kicad_pcb"
            out.unlink(missing_ok=True)
            fill = {"input": str(inp), "output": str(out), "budget_s": f"{float(p['budget_s']):g}", "seed": "0"}
            st, wall = e2e.run_command([a.format(**fill) for a in V74_CMD], ROOT, float(p["budget_s"]) + 120,
                                       wk / "router.log")
            return {"status": st, "wall_s": round(wall, 3), "routed": out if out.is_file() else None, "tree": "."}
        route_fn = route_b
    row = e2e.score(src / "place/input.kicad_pcb", src / "place/fixed.json", src / "placed.kicad_pcb", work, pin,
                    route_fn=route_fn)
    t = row.get("tiers") or {}
    return {"job": j["job"], "arm": j["arm"], "run": j["run"], "board": b, "budget_s": j["budget_s"],
            "wall_s": (row.get("router") or {}).get("wall_s"), "opens": (t.get("detail") or {}).get("unconnected_legal"),
            "T3": t.get("T3_drc_errors"), "T1": t.get("T1_shorts"), "clean": bool(t.get("clean_pass")),
            "done": time.strftime("%Y-%m-%dT%H:%M:%S")}


def summarize():
    rows = [json.loads(line) for line in open(OUT / "rows.jsonl")]
    s = {}
    for r in rows:
        s.setdefault(r["arm"], {}).setdefault(f"r{r['run']}", []).append(r)
    summ = {a: {k: {"n": len(v), "clean": sum(x["clean"] for x in v), "opens": sum(x["opens"] or 0 for x in v),
                    "clean_boards": sorted(x["board"] for x in v if x["clean"])} for k, v in d.items()}
            for a, d in s.items()}
    (OUT / "summary.json").write_text(json.dumps(summ, indent=1))
    return {a: {k: v["clean"] for k, v in d.items()} for a, d in summ.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--go", action="store_true")
    ap.add_argument("--arms", default="A,B")
    ap.add_argument("--runs", type=int, default=2)
    ap.add_argument("--only", default="")
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    if a.out:
        global OUT
        OUT = ROOT / a.out
    js = jobs(a.arms.split(","), a.runs, set(filter(None, a.only.split(","))))
    walls = {r["board"]: r["router"]["wall_s"] for r in map(json.loads, open(V9)) if r.get("router")}
    print(json.dumps({"jobs": len(js), "eta_h_per_arm": eta_h(js, walls), "parallel": {"A": 2, "B": 1}}))
    if not a.go:
        return
    OUT.mkdir(parents=True, exist_ok=True)
    for arm in a.arms.split(","):
        todo = [j for j in js if j["arm"] == arm]
        with ThreadPoolExecutor(max_workers=2 if arm == "A" else 1) as ex:
            for r in ex.map(run_job, todo):
                with open(OUT / "rows.jsonl", "a") as f:
                    f.write(json.dumps(r) + "\n")
    print(json.dumps(summarize()))


if __name__ == "__main__":
    main()
