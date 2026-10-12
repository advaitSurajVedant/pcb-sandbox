"""pcb-1kwl [measure], informational: on the BUDGET boards of place-v2 under placement-v4, was Freerouting still
closing connections when the time limit cut it? Stored files only; nothing is routed. One word: TIME-BOUND /
NOT-TIME-BOUND / NOT MEASURED. Writes runs/builder/pv2-budget-time/{table.tsv,summary.json,README.md}.
usage: python3 scripts/pv2_budget_time.py     (prints at most 20 lines)"""
import csv
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
B = ROOT / "runs/builder"
OUT = B / "pv2-budget-time"
SETS = {"pool31": (B / "pool-v2-route", B / "pool-v2-route-b"), "b6": (B / "pool-v2-b6/v4", B / "pool-v2-b6/v4b")}
STAGE_TSV = ROOT / "runs/lead/plan-053748/stage.tsv"
OPEN_TSV = B / "pool-open-stage/table.tsv"
SUITE = 35
MARGIN = 0.010
NOT_MEASURED_AT = 0.0531          # more than half of the 8 boards' worth (fixed in the task)
HORIZON_S = 240.0
MIN_STOP_S = 200.0

TS = re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\.\d+)")
START = re.compile(r"Auto-routing stage started .* for (\d+) unrouted items")
PASS = re.compile(r"Auto-routing pass #(\d+) .*\((\d+) unrouted and \d+ violations\)")
STOP_LIMIT = re.compile(r"Auto-routing stage completed with timeout.*\((\d+) unrouted")
STOP_OWN = re.compile(r"has not improved by more than.*\((\d+) items? still unconnected")


def _t(line):
    m = TS.match(line)
    if not m:
        raise ValueError("no time stamp: %r" % line[:60])
    return datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S.%f").timestamp()


def read_log(text):
    """Pass-line reader. Returns dict(u_start, passes=[(t_s, u)], t_stop, u_stop, stop='LIMIT'|'OWN').
    Raises ValueError when the start line, the pass lines or the stop line is missing."""
    start = None
    passes = []
    stop = None
    for ln in text.splitlines():
        if start is None:
            m = START.search(ln)
            if m:
                start = (_t(ln), int(m.group(1)))
            continue
        if stop is not None:
            break
        m = PASS.search(ln)
        if m:
            passes.append((_t(ln) - start[0], int(m.group(2))))
            continue
        m = STOP_LIMIT.search(ln)
        if m:
            stop = ("LIMIT", _t(ln) - start[0], int(m.group(1)))
            continue
        m = STOP_OWN.search(ln)
        if m:
            stop = ("OWN", _t(ln) - start[0], int(m.group(1)))
    if start is None:
        raise ValueError("no stage start line")
    if not passes:
        raise ValueError("no pass lines")
    if stop is None:
        raise ValueError("no stop line")
    return {"u_start": start[1], "passes": passes, "stop": stop[0], "t_stop": stop[1], "u_stop": stop[2]}


def u_at(rd, t):
    """Unrouted in the last pass line at or before t seconds (the start count if none)."""
    u = rd["u_start"]
    for ts, uu in rd["passes"]:
        if ts <= t:
            u = uu
    return u


def t_last_drop(rd):
    prev, last = rd["u_start"], None
    for ts, u in rd["passes"]:
        if u < prev:
            last = ts
        prev = u
    return last


def route_cols(rd):
    ts = rd["t_stop"]
    us = rd["u_stop"]
    return {"t_stop": round(ts, 1), "u_start": rd["u_start"], "u_60": u_at(rd, 60), "u_120": u_at(rd, 120),
            "u_180": u_at(rd, 180), "u_stop": us, "late60": u_at(rd, ts - 60) - us,
            "late120": u_at(rd, ts - 120) - us, "t_last_drop": None if t_last_drop(rd) is None else round(t_last_drop(rd), 1),
            "passes": len(rd["passes"]), "fr_stop": rd["stop"]}


def proj(stage, t_stop, late, final_open, conn, key=120):
    """The rule: rate = late/key; 0 if stage not BUDGET or t_stop < 200; proj = min(open, rate*240)/conn/35."""
    if stage != "BUDGET" or t_stop is None or t_stop < MIN_STOP_S or late is None or not conn:
        return 0.0
    rate = max(0.0, late / key)
    return min(final_open, rate * HORIZON_S) / conn / SUITE


def word(p, n_notread_worth):
    if n_notread_worth > NOT_MEASURED_AT:
        return "NOT MEASURED"
    return "TIME-BOUND" if p >= MARGIN - 1e-12 else "NOT-TIME-BOUND"


# ---------------------------------------------------------------- stored records
def read_run(d):
    sys.path.insert(0, str(ROOT / "scripts"))
    import pool_open_stage as pos
    return pos.read_run(d), pos


def tsv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    boards = [r["board"] for r in tsv(STAGE_TSV) if "BUDGET" in r["stage"]]
    opens = tsv(OPEN_TSV)
    rows = []
    for b in boards:
        want = []
        for r in opens:
            if r["board"] == b:
                d = SETS[r["set"]][0 if r["route"] == "a" else 1] / b
                want.append((r["route"], d, r["stage"], int(r["connections"]), int(r["open"])))
        for hr in ("r1", "r2"):
            d = B / "pool-ref-route" / b / hr
            if d.is_dir():
                want.append((hr, d, None, None, None))
        for route, d, stage, conn, nopen in want:
            rec = {"board": b, "route": route, "conn": conn, "stage": stage, "final_open": nopen, "note": ""}
            try:
                run, pos = read_run(d)
                if stage is None:
                    conn, nopen = run["connections"], run["open"]
                    rec["conn"], rec["final_open"] = conn, nopen
                    rec["stage"] = "NOT OPEN" if nopen == 0 else pos.classify(run)[0]
                rec["deleted_items"], rec["fallback_added"] = run["deleted_items"], run["fallback_added"]
                rd = read_log((d / "wd/fr-work/freerouting.log").read_text(errors="replace"))
                rec.update(route_cols(rd))
            except (OSError, ValueError, KeyError) as e:
                rec["stage"] = "NOT READ"
                rec["note"] = "%s: %s" % (type(e).__name__, e)
            rows.append(rec)
    cols = ["board", "route", "conn", "stage", "fr_stop", "t_stop", "u_start", "u_60", "u_120", "u_180", "u_stop",
            "late60", "late120", "t_last_drop", "passes", "final_open", "deleted_items", "fallback_added", "note"]
    with open(OUT / "table.tsv", "w", newline="") as f:
        w = csv.DictWriter(f, cols, delimiter="\t", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    def p_of(r, key):
        return proj(r["stage"], r.get("t_stop"), r.get("late%d" % key), r["final_open"], r["conn"], key)

    per = []
    for b in boards:
        a = next((r for r in rows if r["board"] == b and r["route"] == "a"), None)
        c = next((r for r in rows if r["board"] == b and r["route"] == "b"), None)
        pr = {}
        for key in (120, 60):
            pa, pb = (p_of(r, key) if r and r["stage"] != "NOT READ" else 0.0 for r in (a, c))
            pr["min%d" % key], pr["max%d" % key] = min(pa, pb), max(pa, pb)
        hum = [r for r in rows if r["board"] == b and r["route"] in ("r1", "r2")]
        pr["human120"] = max([p_of(r, 120) for r in hum if r["stage"] != "NOT READ"] or [0.0])
        pr["human60"] = max([p_of(r, 60) for r in hum if r["stage"] != "NOT READ"] or [0.0])
        nr = [r for r in (a, c) if r is None or r["stage"] == "NOT READ"]
        pr.update(board=b, notread=len(nr))
        per.append(pr)
    P = sum(x["min120"] for x in per)
    # NOT READ worth: each board's worth is its stage.tsv 'worth'
    worth = {r["board"]: float(r["worth"]) for r in tsv(STAGE_TSV)}
    nr_worth = sum(worth[x["board"]] * x["notread"] / 2 for x in per)
    wd = word(P, nr_worth)
    summ = {"word": wd, "P": round(P, 6), "P_max_ab": round(sum(x["max120"] for x in per), 6),
            "P_late60": round(sum(x["min60"] for x in per), 6),
            "P_human120": round(sum(x["human120"] for x in per), 6),
            "P_human60": round(sum(x["human60"] for x in per), 6),
            "not_read_worth": round(nr_worth, 6), "boards": per}
    (OUT / "summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps({k: v for k, v in summ.items() if k != "boards"}))
    for x in per:
        print("%-44s proj_board %.5f  (max %.5f, late60 %.5f, human %.5f)" % (
            x["board"][:44], x["min120"], x["max120"], x["min60"], x["human120"]))


if __name__ == "__main__":
    main()
