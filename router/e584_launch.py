"""E584 launcher: routes each diagnostic arm ALONE, serial, exactly as E581 did (fr-keepout v74 explicit pin = the stored
inner_router of the board's v10 row, route_s budget of the row, seed 0, PCB_STAGES=1, e2e.score on the arm's placed board).
Arms (built by scripts/e584_build.py into runs/e584/arms/<arm>/placed.kicad_pcb):
  bobc-turned  : bobc_matrix_clock, our E581 layout with U2,U3,U4,DS3,DS4 turned 180 deg in place
  exg-u1-des   : ExG, placer state0 with U1 fixed at the designer's pose (VOID if P0 fails)
  exg-u1-ours  : ExG, placer state0 with U1 fixed at our picked pose (control)
Measurement only: no router or placer change. Every arm is P0-checked here again; a failing arm is skipped (void).
Resumable (a done arm in rows.jsonl is skipped). Default = dry run (arm list, ETA, writes <out>/dry.json).
--go launches. usage: uv run python router/e584_launch.py [--go] [--only ARM,...] [--out runs/e584/out]"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
V10 = ROOT / "runs/eval/joint-search-v10-place-v2-rs2-e14-pin74-r1/place-v2-rs2"
ARMS = {"bobc-turned": "bobc_matrix_clock", "exg-u1-des": "OpenHardwareExG_Shield_OpenHardwareExG_Shield",
        "exg-u1-ours": "OpenHardwareExG_Shield_OpenHardwareExG_Shield",
        "exg-u1-near": "OpenHardwareExG_Shield_OpenHardwareExG_Shield"}
BASE = {"bobc-turned": 29, "exg-u1-des": 30, "exg-u1-ours": 30, "exg-u1-near": 30}
THIRD = {"exg-u1-near"}  # routed only when named in --arms (third arm, launched on its own)  # E581 alone, informational
OVERHEAD_S = 60.0


def row_of(board):
    for line in open(V10 / "rows.jsonl"):
        r = json.loads(line)
        if r["board"] == board:
            return r
    raise KeyError(board)


def p0_arm(arm):
    from eval import placement
    b = ARMS[arm]
    S = V10 / b / "place"
    p = ROOT / "runs/e584/arms" / arm / "placed.kicad_pcb"
    if not p.is_file():
        return False, ["no placed board"]
    r = placement.check(S / "input.kicad_pcb", p, S / "fixed.json")
    return bool(r["P0_ok"]), [str(x)[:160] for x in r["reasons"][:4]]


def run_arm(arm, out):
    from eval import e2e
    b = ARMS[arm]
    r = row_of(b)
    S = V10 / b / "place"
    work = out / arm
    pin = {k: r["inner_router"][k] for k in e2e.PIN_KEYS}
    pin["budget_s"] = r["budget_s"]["route_s"]
    pin["seed"] = 0
    placed = e2e.copy_board(ROOT / "runs/e584/arms" / arm / "placed.kicad_pcb", work / "in" / "placed.kicad_pcb")  # staged apart: route() copies it to work/placed.kicad_pcb
    e2e.input_rules(S / "input.kicad_pcb", placed)
    row = e2e.score(S / "input.kicad_pcb", S / "fixed.json", placed, work, pin)
    t = row.get("tiers") or {}
    d = t.get("detail") or {}
    return {"arm": arm, "board": b, "required": d.get("required"), "opens": d.get("unconnected_legal"),
            "drc": t.get("T3_drc_errors"), "shorts": t.get("T1_shorts"), "vias": t.get("T5_vias"),
            "wall_s": (row.get("router") or {}).get("wall_s"), "budget_s": pin["budget_s"], "flags": t.get("flags"),
            "e581_alone": BASE[arm], "done": time.strftime("%Y-%m-%dT%H:%M:%S")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--go", action="store_true")
    ap.add_argument("--only", "--arms", dest="only", default="")
    ap.add_argument("--out", default="runs/e584/out")
    a = ap.parse_args()
    out = ROOT / a.out
    out.mkdir(parents=True, exist_ok=True)
    rows_f = out / "rows.jsonl"
    done = {json.loads(x)["arm"] for x in open(rows_f)} if rows_f.is_file() else set()
    only = set(filter(None, a.only.split(",")))
    jobs, void = [], {}
    for arm in ARMS:
        if (only and arm not in only) or (not only and arm in THIRD) or arm in done:
            continue
        ok, why = p0_arm(arm)
        if ok:
            jobs.append(arm)
        else:
            void[arm] = why
    eta = sum(row_of(ARMS[x])["budget_s"]["route_s"] * 1.1 + OVERHEAD_S for x in jobs) / 3600
    summary = {"arms": jobs, "void": void, "eta_h": round(eta, 2), "done": sorted(done)}
    print(json.dumps(summary)[:1500])
    if not a.go:
        (ROOT / "runs/e584/dry.json").write_text(json.dumps(summary, indent=1))
        return
    os.environ["PCB_STAGES"] = "1"
    for arm in jobs:  # serial; bobc first (shortest budget)
        row = run_arm(arm, out)
        with open(rows_f, "a") as f:
            f.write(json.dumps(row) + "\n")
    (out / "void.json").write_text(json.dumps(void, indent=1))


if __name__ == "__main__":
    main()
