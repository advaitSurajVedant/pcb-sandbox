"""pcb-uzgx [measure, informational]: fresh routes of side S (search state 0) and side I (returned) on 7 BETTER boards.

usage:
  uv run python scripts/pc2_confirm.py wave N      N in 1..8 (rep = (N-1)//4+1, board group = (N-1)%4; 2 boards x 2 sides)
  python3 scripts/pc2_confirm.py table             write table.tsv and summary.json from what exists
Route = eval.e2e main on the board's input.kicad_pcb + fixed.json with the placed board, pinned router, budget 300,
the same call as scripts/pool_search.py's confirm (_one). Value = tiers.detail.unconnected_legal; T2 = T2_legal_completion.
"""
import csv
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "runs/builder/pool-confirm2"
PL = ROOT / "runs/builder/pl"
CPUS = "8-15,24-31"
LOAD_LIMIT = 8.0
KILL_S = 540
SIDES = ("S", "I")


def cls(i_vals, s_vals):
    """i_vals, s_vals: lists of open counts (2 each for a class). None when fewer than 2 + 2 counted routes."""
    if len(i_vals) < 2 or len(s_vals) < 2:
        return "OUT"
    if max(i_vals) < min(s_vals):
        return "HOLDS"
    if min(i_vals) > max(s_vals):
        return "REVERSED"
    return "OVERLAP"


def word(classes):
    """classes: list of per-board class strings. Returns (word, n)."""
    n = sum(1 for c in classes if c != "OUT")
    h = sum(1 for c in classes if c == "HOLDS")
    if n < 6:
        return "NOT MEASURED", n
    if h >= 4:
        return "PLACEMENT-EFFECT", n
    if h == 3:
        return "LEAN", n
    return "RESAMPLING", n


def boards():
    return list(json.load(open(OUT / "item0.json"))["boards"])


def load1():
    return float(open("/proc/loadavg").read().split()[0])


def route_cmd(b, placed, wd):
    code = ("import sys; sys.path.insert(0, %r); from eval import e2e; sys.exit(e2e.main(sys.argv[1:]))" % str(ROOT))
    return ["taskset", "-c", CPUS, "uv", "run", "python", "-c", code, str(PL / b / "input.kicad_pcb"),
            str(PL / b / "fixed.json"), str(placed), str(wd), "--budget-s", "300", "--seed", "0"]


def wave(n):
    rep = (n - 1) // 4 + 1
    g = (n - 1) % 4
    bs = boards()[2 * g: 2 * g + 2]
    t = time.time()
    while load1() > LOAD_LIMIT and time.time() - t < 180:
        time.sleep(10)
    l1 = load1()
    item = json.load(open(OUT / "item0.json"))["boards"]
    procs = []
    for b in bs:
        for s in SIDES:
            d = OUT / b / ("%s-r%d" % (s, rep))
            if (d / "row.json").exists():
                continue
            d.mkdir(parents=True, exist_ok=True)
            placed = item[b][s]
            lf = open(d / "out.log", "w")
            p = subprocess.Popen(route_cmd(b, placed, d / "wd"), cwd=ROOT, stdout=lf, stderr=subprocess.STDOUT,
                                 start_new_session=True)
            procs.append((d, p, time.time()))
    for d, p, t0 in procs:
        try:
            rc = p.wait(timeout=max(1, KILL_S - (time.time() - t0)))
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
            rc = "killed"
        (d / "row.json").write_text(json.dumps({"rc": rc, "wall_s": round(time.time() - t0, 1), "load1": l1,
                                                 "loaded": l1 > LOAD_LIMIT, "wave": n}))
    print(json.dumps({"wave": n, "boards": len(bs), "load1": l1, "routes": len(procs)}))


def read(d):
    rj = d / "row.json"
    if not rj.exists():
        return None
    r = json.load(open(rj))
    wj = d / "wd/row.json"
    v = {"rc": r["rc"], "loaded": r["loaded"], "load1": r["load1"], "open": None, "T2": None}
    if wj.exists():
        t = json.load(open(wj)).get("tiers", {})
        v["open"] = t.get("detail", {}).get("unconnected_legal")
        v["T2"] = t.get("T2_legal_completion")
    v["counted"] = v["rc"] == 0 and v["open"] is not None and v["T2"] is not None and not v["loaded"]
    return v


def table():
    item = json.load(open(OUT / "item0.json"))["boards"]
    rows, classes = [], []
    mean = lambda xs: sum(xs) / len(xs) if xs else None
    dsum = 0.0
    for b in item:
        e = item[b]
        vals = {s: [read(OUT / b / ("%s-r%d" % (s, r))) for r in (1, 2)] for s in SIDES}
        opens = {s: [v["open"] for v in vals[s] if v and v["counted"]] for s in SIDES}
        t2 = {s: [v["T2"] for v in vals[s] if v and v["counted"]] for s in SIDES}
        c = cls(opens["I"], opens["S"])
        classes.append(c)
        dt = (mean(t2["I"]) - mean(t2["S"])) if t2["I"] and t2["S"] else None
        if dt is not None:
            dsum += dt
        f = lambda v: "" if not v else ("%s%s" % (v["open"], "" if v["counted"] else "*"))
        g = lambda v: "" if not v or v["T2"] is None else "%.4f" % v["T2"]
        rows.append([b, f(vals["S"][0]), f(vals["S"][1]), f(vals["I"][0]), f(vals["I"][1]),
                     g(vals["S"][0]), g(vals["S"][1]), g(vals["I"][0]), g(vals["I"][1]),
                     "/".join(str(x["load1"]) if x else "" for x in vals["S"] + vals["I"]), c,
                     e["open_a"], e["open_b"], e["s0"], e["best"], "" if dt is None else "%.4f" % dt])
    hdr = ["board", "S_r1", "S_r2", "I_r1", "I_r2", "T2_S_r1", "T2_S_r2", "T2_I_r1", "T2_I_r2", "load1_S1/S2/I1/I2",
           "class", "stored_open_a", "stored_open_b", "stored_s0", "stored_best", "dT2_I_minus_S"]
    with open(OUT / "table.tsv", "w") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(hdr)
        w.writerows(rows)
    wd, n = word(classes)
    cc = {k: classes.count(k) for k in ("HOLDS", "REVERSED", "OVERLAP", "OUT")}
    s = {"informational": True, "word": wd, "n": n, "classes": cc, "sum_dT2": round(dsum, 4),
         "sum_dT2_over_35": round(dsum / 35, 5), "note": "* in table = route not counted (rc, missing value or LOADED wave)"}
    json.dump(s, open(OUT / "summary.json", "w"), indent=1)
    print(json.dumps(s))


if __name__ == "__main__":
    if sys.argv[1] == "wave":
        wave(int(sys.argv[2]))
    else:
        table()
