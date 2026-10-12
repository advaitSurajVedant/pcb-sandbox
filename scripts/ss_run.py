"""pcb-umd6 items 1-2: early screen (140 s routes) and confirm (full routes) of the spread0/spread3 placements.

usage (uv run python scripts/ss_run.py ...):
  early N      run wave N (1-based) of waves.json: 4 routes, each stopped 140 s after its start
  early-table  early.tsv + early_class.json from the early logs (class of each live side against I's stored u120)
  confirm N    run confirm wave N (1-based) of confirm_waves.json (made by `confirm-plan`)
  confirm-plan pick the confirm sides (early class X-EARLY-HOLDS, cap 4) and write confirm_waves.json
  table        table.tsv + summary.json (word C)
"""
import csv
import datetime as dt
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import m8_lib as L  # noqa: E402

OUT = ROOT / "runs/builder/spread-screen"
PL = ROOT / "runs/builder/pl"
M8 = ROOT / "runs/builder/margin8"
CPUS = "8-15,24-31"
EARLY_KILL_S = 140
CONF_KILL_S = 540


def load1():
    return float(open("/proc/loadavg").read().split()[0])


def item0():
    return json.load(open(OUT / "item0.json"))["boards"]


def route_cmd(b, placed, wd):
    code = "import sys; sys.path.insert(0, %r); from eval import e2e; sys.exit(e2e.main(sys.argv[1:]))" % str(ROOT)
    return ["taskset", "-c", CPUS, "uv", "run", "python", "-c", code, str(PL / b / "input.kicad_pcb"),
            str(PL / b / "fixed.json"), str(placed), str(wd), "--budget-s", "300", "--seed", "0"]


def kill(p):
    try:
        os.killpg(p.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass


def load_samples(t0, t1):
    """1-minute load samples of runs/state/load.tsv between two epoch times."""
    out = []
    try:
        for ln in open(ROOT / "runs/state/load.tsv"):
            c = ln.split("\t")
            t = dt.datetime.strptime(c[0], "%Y-%m-%dT%H:%M:%S").timestamp()
            if t0 <= t <= t1:
                out.append(float(c[1]))
    except Exception:
        pass
    return out


def run_wave(routes, folder_fn, kill_s, tag, n):
    t = time.time()
    while load1() > 6.0 and time.time() - t < 180:
        time.sleep(10)
    l1 = load1()
    it = item0()
    procs = []
    w0 = time.time()
    for r in routes:
        d = folder_fn(r)
        if (d / "row.json").exists():
            continue
        d.mkdir(parents=True, exist_ok=True)
        placed = ROOT / (it[r["board"]]["I"] if r["side"] == "I" else it[r["board"]][r["side"]]["path"])
        lf = open(d / "out.log", "w")
        p = subprocess.Popen(route_cmd(r["board"], placed, d / "wd"), cwd=ROOT, stdout=lf, stderr=subprocess.STDOUT,
                             start_new_session=True)
        procs.append((d, p, time.time()))
    rows = []
    for d, p, t0 in procs:
        try:
            rc = p.wait(timeout=max(1, kill_s - (time.time() - t0)))
        except subprocess.TimeoutExpired:
            kill(p)
            p.wait()
            rc = "stopped-%ds" % kill_s
        rows.append((d, rc, round(time.time() - t0, 1)))
    w1 = time.time()
    for p in [x[1] for x in procs]:
        kill(p)
    smp = load_samples(w0, w1)
    l_after = load1()
    mx = max(smp + [l1, l_after])
    loaded = mx > 20
    for d, rc, s in rows:
        (d / "row.json").write_text(json.dumps({"rc": rc, "wall_s": s, "load1": l1, "load_after": l_after,
                                                 "load_max": mx, "loaded": loaded, "wave": "%s%d" % (tag, n)}))
    print(json.dumps({"wave": "%s%d" % (tag, n), "routes": len(procs), "load_before": l1, "load_after": l_after,
                      "load_max": mx, "loaded": loaded}))


def early_dir(r):
    return OUT / r["board"] / ("%s-e%d" % (r["side"], r["rep"]))


def conf_dir(r):
    return OUT / r["board"] / ("%s-r%d" % (r["side"], r["rep"]))


def i_u120():
    """I's 4 stored u120 per board from margin8/early.tsv (side I)."""
    v = {}
    for ln in open(M8 / "early.tsv").read().splitlines()[1:]:
        c = ln.split("\t")
        if c[1] == "I":
            v.setdefault(c[0], []).append(int(c[8]) if c[8] not in ("", "None") else None)
    return v


def read_u120(d):
    log = d / "wd/fr-work/freerouting.log"
    if not log.exists():
        return None
    ps = L.parse_log(open(log, errors="replace").read().splitlines())
    return None if ps is None else L.u_at(ps, 120)


def early_class(x_vals, i_vals):
    """X-EARLY-HOLDS = both below all 4; X-EARLY-REVERSED = both above all 4; OUT = a reading is missing."""
    if len(x_vals) < 2 or None in x_vals or len(i_vals) < 4 or None in i_vals:
        return "OUT"
    if max(x_vals) < min(i_vals):
        return "X-EARLY-HOLDS"
    if min(x_vals) > max(i_vals):
        return "X-EARLY-REVERSED"
    return "OVERLAP"


def early_table():
    it = item0()
    iu = i_u120()
    res, rows = {}, []
    for b in it:
        for s in ("X0", "X3"):
            if it[b][s]["state"] != "LIVE":
                res["%s|%s" % (b, s)] = {"class": it[b][s]["state"]}
                continue
            ds = [early_dir({"board": b, "side": s, "rep": r}) for r in (1, 2)]
            ok = [json.load(open(d / "row.json")) if (d / "row.json").exists() else None for d in ds]
            vals = [read_u120(d) for d in ds]
            loaded = any(o and o["loaded"] for o in ok)
            c = "LOADED" if loaded else early_class(vals, iu.get(b, []))
            gap = (min(iu[b]) - max(vals)) if c == "X-EARLY-HOLDS" else None
            res["%s|%s" % (b, s)] = {"u120": vals, "I_u120": iu.get(b), "class": c, "gap": gap}
            rows.append([b, s] + vals + iu.get(b, []) + [c, gap])
    with open(OUT / "early.tsv", "w") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["board", "side", "u120_e1", "u120_e2", "I1", "I2", "I3", "I4", "early_class", "gap"])
        w.writerows(rows)
    json.dump(res, open(OUT / "early_class.json", "w"), indent=1)
    cnt = {}
    for v in res.values():
        cnt[v["class"]] = cnt.get(v["class"], 0) + 1
    print(json.dumps(cnt))


def confirm_plan():
    ec = json.load(open(OUT / "early_class.json"))
    h = [(k, v["gap"]) for k, v in ec.items() if v["class"] == "X-EARLY-HOLDS"]
    h.sort(key=lambda kv: (-kv[1], kv[0]))
    chosen, capped = h[:4], h[4:]
    # two boards x (X, I) per wave when possible: each wave holds both sides of a board; r1 and r2 in different waves
    waves = []
    for rep in (1, 2):
        for i in range(0, len(chosen), 2):
            ws = []
            for k, _ in chosen[i:i + 2]:
                b, s = k.split("|")
                ws += [{"board": b, "side": s, "rep": rep}, {"board": b, "side": "I", "rep": rep}]
            waves.append(ws)
    json.dump({"waves": waves, "chosen": [k for k, _ in chosen], "NOT-CONFIRMED-CAP": [k for k, _ in capped]},
              open(OUT / "confirm_waves.json", "w"), indent=1)
    print(json.dumps({"chosen": [k for k, _ in chosen], "capped": [k for k, _ in capped], "n_waves": len(waves)}))


def read_final(d):
    rj = d / "row.json"
    if not rj.exists():
        return None
    r = json.load(open(rj))
    v = {"rc": r["rc"], "loaded": r["loaded"], "open": None, "T2": None, "p0": None, "short": None}
    wj = d / "wd/row.json"
    if wj.exists():
        row = json.load(open(wj))
        t = row.get("tiers", {})
        v["open"] = t.get("detail", {}).get("unconnected_legal")
        v["T2"] = t.get("T2_legal_completion")
        v["p0"] = t.get("P0_ok", t.get("P0"))
        v["short"] = t.get("detail", {}).get("shorts", t.get("detail", {}).get("short_count"))
    v["counted"] = v["rc"] == 0 and v["open"] is not None and v["T2"] is not None and not v["loaded"] \
        and v["p0"] in (True, 1, None) and not v["short"]
    return v


def final_table():
    plan = json.load(open(OUT / "confirm_waves.json")) if (OUT / "confirm_waves.json").exists() else \
        {"chosen": [], "NOT-CONFIRMED-CAP": []}
    ec = json.load(open(OUT / "early_class.json"))
    per, rows, zero = {}, [], []
    mean = lambda xs: sum(xs) / len(xs) if xs else None
    for k in plan["chosen"]:
        b, s = k.split("|")
        vals = {x: [read_final(conf_dir({"board": b, "side": x, "rep": r})) for r in (1, 2)] for x in (s, "I")}
        op = {x: [v["open"] for v in vals[x] if v and v["counted"]] for x in vals}
        t2 = {x: [v["T2"] for v in vals[x] if v and v["counted"]] for x in vals}
        c = L.xclass(op[s], op["I"])
        per[k] = c
        if len(op[s]) == 2 and max(op[s]) == 0:
            zero.append(k)
        rows.append([b, s] + op[s] + op["I"] + [t2[s], t2["I"], c])
    with open(OUT / "table.tsv", "w") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["board", "side", "open_X", "open_I", "T2_X", "T2_I", "class"])
        for r in rows:
            w.writerow([r[0], r[1], r[2:4], r[4:6], r[6], r[7], r[8]])
    boards_hold = sorted({k.split("|")[0] for k, c in per.items() if c == "X-HOLDS"})
    n = len(boards_hold)
    word = "SPREAD-ROOM" if n >= 2 else ("SPREAD-LEAN" if n == 1 else "NO-SPREAD-ROOM")
    s = {"informational": True, "word_C": word, "boards_with_confirmed_X-HOLDS": boards_hold, "per_side": per,
         "early_counts": {c: sum(1 for v in ec.values() if v["class"] == c) for c in {v["class"] for v in ec.values()}},
         "confirmed_sides_reaching_0_open": zero, "not_confirmed_cap": plan["NOT-CONFIRMED-CAP"]}
    json.dump(s, open(OUT / "summary.json", "w"), indent=1)
    print(json.dumps({"word_C": word, "boards": boards_hold, "per_side": per}))


def main():
    m = sys.argv[1]
    if m == "early":
        n = int(sys.argv[2])
        w = json.load(open(OUT / "waves.json"))[n - 1]
        run_wave(w, early_dir, EARLY_KILL_S, "e", n)
    elif m == "confirm":
        n = int(sys.argv[2])
        w = json.load(open(OUT / "confirm_waves.json"))["waves"][n - 1]
        run_wave(w, conf_dir, CONF_KILL_S, "c", n)
    elif m == "early-table":
        early_table()
    elif m == "confirm-plan":
        confirm_plan()
    else:
        final_table()


if __name__ == "__main__":
    main()
