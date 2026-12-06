"""E580 launcher: fr-keepout v74 (explicit pin, the stored inner_router of each pin74 row) on the DESIGNER's part
positions (data/boards/placement/<id>/reference.kicad_pcb, copper-free) of the 14 unclean end-to-end boards of
joint-search-v10-place-v2-rs2-e14-pin74-r1, 2 runs each, serial, at the row's route_s budget, seed 0, PCB_STAGES=1.
Input form = the row's place/ dir (rs2 rule files, fixed.json) with the designer's board as the placed board.
Measurement only: no router or placer change. Resumable (a done job in rows.jsonl is skipped).
Default = dry run (job list, ETA). --go launches; --only B1,B2 limits boards; --runs N (1 = run 1 only); --run-index K (only run K, later, same --out; done jobs skipped); --out DIR.
At the end of a full run, writes <out>/table.md (opens e2e v designer placement, CALL).
usage: uv run python router/e580_launch.py [--go] [--only BOARD,...] [--runs 2] [--out runs/e580/out] [--table]"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
V10 = ROOT / "runs/eval/joint-search-v10-place-v2-rs2-e14-pin74-r1/place-v2-rs2"
E575_B = ROOT / "runs/e575/out2/rows.jsonl"
DESIGNER = ROOT / "data/boards/placement"
OUT = ROOT / "runs/e580/out"
OVERHEAD_S = 60.0


def v10_rows():
    return [json.loads(line) for line in open(V10 / "rows.jsonl")]


def unclean(r):
    t = r["tiers"]
    return not (t["T2_legal_completion"] is not None and t["T2_legal_completion"] >= 1 and t["T1_shorts"] == 0
                and t["T3_drc_errors"] == 0)


def boards():
    return [r for r in v10_rows() if unclean(r)]


def run_job(r, k, out):
    from eval import e2e
    b = r["board"]
    S = V10 / b / "place"
    work = out / f"r{k}" / b
    pin = {kk: r["inner_router"][kk] for kk in e2e.PIN_KEYS}
    pin["budget_s"] = r["budget_s"]["route_s"]
    pin["seed"] = 0
    placed = e2e.copy_board(DESIGNER / b / "reference.kicad_pcb", work / "designer" / "placed.kicad_pcb")
    e2e.input_rules(S / "input.kicad_pcb", placed)  # the input's rule files over the designer's own
    seen = {}
    real = e2e.placement.check

    def check(*args, **kw):  # the designer's layouts may fail P0 (courtyards): measure routing anyway, keep the reasons
        p0 = real(*args, **kw)
        seen["reasons"] = [str(x)[:120] for x in p0["reasons"][:6]]
        seen["P0_real"] = bool(p0["P0_ok"])
        p0["P0_ok"] = True
        return p0
    e2e.placement.check = check
    try:
        row = e2e.score(S / "input.kicad_pcb", S / "fixed.json", placed, work, pin)
    finally:
        e2e.placement.check = real
    t = row.get("tiers") or {}
    d = t.get("detail") or {}
    required = d.get("required")
    return {"job": f"r{k}/{b}", "board": b, "run": k, "required": required,
            "required_expected": r["tiers"]["detail"]["required"],
            "required_ok": required == r["tiers"]["detail"]["required"] if required is not None else None,
            "opens": d.get("unconnected_legal"), "drc": t.get("T3_drc_errors"), "shorts": t.get("T1_shorts"),
            "vias": t.get("T5_vias"), "hpwl_mm": d.get("hpwl_mm"), "P0_real": seen.get("P0_real"), "p0_reasons": seen.get("reasons"),
            "wall_s": (row.get("router") or {}).get("wall_s"), "budget_s": pin["budget_s"],
            "flags": t.get("flags"), "done": time.strftime("%Y-%m-%dT%H:%M:%S")}


def read_rows(out):
    f = out / "rows.jsonl"
    return [json.loads(line) for line in open(f)] if f.is_file() else []


def table(out):
    rows = read_rows(out)
    e575 = {}
    if E575_B.is_file():
        for x in map(json.loads, open(E575_B)):
            if x["arm"] == "B" and x.get("opens") is not None:
                e575[x["board"]] = x["opens"]
    lines = ["| board | req | e2e opens (min of Referee, e575 run) | designer r1 | designer r2 | vias r1/r2 | wall/budget s | hpwl ours | hpwl designer |",
             "|---|---|---|---|---|---|---|---|---|"]
    stats = []
    for r in boards():
        b = r["board"]
        mine = {x["run"]: x for x in rows if x["board"] == b}
        ref = r["tiers"]["detail"]["unconnected_legal"]
        e2e_o = min([ref] + ([e575[b]] if b in e575 else []))
        o1, o2 = (mine.get(1) or {}).get("opens"), (mine.get(2) or {}).get("opens")
        m = mine.get(1) or {}
        lines.append(f"| {b} | {r['tiers']['detail']['required']} | {e2e_o} | {o1} | {o2} | "
                     f"{(mine.get(1) or {}).get('vias')}/{(mine.get(2) or {}).get('vias')} | "
                     f"{m.get('wall_s')}/{r['budget_s']['route_s']} | {r['tiers']['detail'].get('hpwl_mm')} | {m.get('hpwl_mm')} |")
        stats.append((b, e2e_o, o1, o2, m.get("P0_real"), m.get("required_ok")))

    def call(sel):
        sel = [s for s in sel if s[5] is not False]  # required_ok=false rows are left out
        big = [s for s in sel if s[1] >= 5 and s[2] is not None]
        if not big:
            return "NO DATA"
        exg = [s for s in sel if "ExG" in s[0]]
        if any(max(x for x in s[2:4] if x is not None) >= 20 for s in exg if s[2] is not None):
            return "VOID (ExG >= 20 on designer positions)"
        half = sum(1 for s in big if max(x for x in s[2:4] if x is not None) <= s[1] / 2)
        quarter = len(big) / 4
        if half >= len(big) / 2:
            c = "PLACEMENT"
        elif half < quarter:
            c = "ROUTER"
        else:
            c = "MIXED"
        return f"{c} ({half} of {len(big)} boards with >=5 opens have designer opens <= half in both runs)"
    nr = 2 if all(s[3] is not None for s in stats) else 1
    p0 = [s for s in stats if s[4]]
    lines += ["", f"runs counted per board: {nr} (CALL uses the worst of the runs present)",
              "CALL (all): " + call(stats),
              "CALL (without 120-channel): " + call([s for s in stats if "120-channel" not in s[0]]),
              f"CALL (P0_real true only, {len(p0)} boards): " + call(p0)]
    (out / "table.md").write_text("\n".join(lines) + "\n")
    return lines[-2:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--go", action="store_true")
    ap.add_argument("--only", default="")
    ap.add_argument("--runs", type=int, default=2)
    ap.add_argument("--out", default="runs/e580/out")
    ap.add_argument("--run-index", type=int, default=0, help="run only this run number (2 = the second run, later, same --out)")
    ap.add_argument("--table", action="store_true")
    a = ap.parse_args()
    out = ROOT / a.out
    out.mkdir(parents=True, exist_ok=True)
    if a.table:
        print(json.dumps(table(out)))
        return
    only = set(filter(None, a.only.split(",")))
    done = {x["job"] for x in read_rows(out)}
    js = [(r, k) for k in ([a.run_index] if a.run_index else range(1, a.runs + 1)) for r in boards()
          if (not only or any(o in r["board"] for o in only)) and f"r{k}/{r['board']}" not in done]
    eta = sum(r["budget_s"]["route_s"] * 1.1 + OVERHEAD_S for r, _ in js) / 3600
    print(json.dumps({"jobs": len(js), "eta_h": round(eta, 2), "boards": len(boards())}))
    if not a.go:
        return
    os.environ["PCB_STAGES"] = "1"
    for r, k in js:  # serial, run 1 of every board first
        row = run_job(r, k, out)
        with open(out / "rows.jsonl", "a") as f:
            f.write(json.dumps(row) + "\n")
    print(json.dumps(table(out)))


if __name__ == "__main__":
    main()
