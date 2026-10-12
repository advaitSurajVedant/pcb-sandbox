"""pcb-2qnw [measure]: does joint-search-v2 (as registered) close the 22 open pool boards? Informational.

usage (python3 for sets/score, uv run python for wave/confirm):
  python3 scripts/pool_search.py sets              write sets.json (CORE, FLIP, waves of 4) from boards.tsv
  python3 scripts/pool_search.py wave N [N..]      run wave N (boards in parallel, taskset, foreground); N=0: DasBlinkinput alone
  uv run python scripts/pool_search.py confirm     route the returned placement of CLOSED boards (at most 6) with the pin
  python3 scripts/pool_search.py score             write table.tsv and summary.json from what exists
No router edit. The candidate's command is router/candidates/joint-search.json's, budget 300; killed at 420 s.
"""
import csv
import hashlib
import json
import os
import signal
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
B = ROOT / "runs/builder"
OUT = B / "pool-search"
BOARDS = B / "pool-open-stage/boards.tsv"
PL = B / "pl"
CPUS = "8-15,24-31"
BUDGET, KILL_S, CONFIRM_KILL_S = 300, 420, 420
LOAD_LIMIT = 8.0
STATE0 = "v4-spread2"
COLS = ["board", "set", "open_a", "open_b", "s0_unconnected", "best_trial", "best_unconnected", "returned", "class",
        "wall_s", "load1", "confirm_open"]
CLASSES = ["S0-CLOSED", "CLOSED", "BETTER", "CUT", "SAME"]


def classify(rec, open_a, open_b):
    """rec: search record dict (or None = NO-RECORD). Returns the class by the search's own values (spec of pcb-2qnw)."""
    if not rec or "trials" not in rec:
        return "CUT"
    tr = {t.get("setting"): t for t in rec["trials"]}
    s0 = tr.get(STATE0, {}).get("value")
    valued = [t for t in rec["trials"] if t.get("value") is not None]
    if s0 is None or len(valued) < 2:
        return "CUT"
    if s0[0] == 0 and s0[1] == 0:
        return "S0-CLOSED"
    ret = rec.get("returned")
    rv = tr.get(ret, {}).get("value")
    if ret != STATE0 and rv is not None:
        if rv[0] == 0 and rv[1] == 0:
            return "CLOSED"
        if s0[1] - rv[1] >= 2 and s0[1] - rv[1] > abs(open_a - open_b):
            return "BETTER"
    return "SAME"


def word(rows):
    """rows: CORE dicts with cls (class), loaded (bool), confirmed (bool). Word rule fixed in the spec."""
    use = [r for r in rows if r["cls"] != "CUT" and not r.get("loaded")]
    n = len(use)
    if n < 14:
        return "NOT MEASURED", n
    conf = sum(bool(r.get("confirmed")) for r in use)
    if conf >= 3:
        return "SEARCH-CLOSES", n
    if conf <= 2 and sum(r["cls"] in ("CLOSED", "BETTER") for r in use) >= 5:
        return "SEARCH-PARTLY", n
    return "SEARCH-NO", n


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def make_sets():
    rows = sorted(csv.DictReader(open(BOARDS), delimiter="\t"), key=lambda r: r["board"])
    core = [r["board"] for r in rows if int(r["open_a"]) > 0 and int(r["open_b"]) > 0]
    flip = [r["board"] for r in rows if r["board"] not in core]
    ok = lambda b: (PL / b / "input.kicad_pcb").exists() and (PL / b / "fixed.json").exists()
    noin = [b for b in core + flip if not ok(b)]
    run = [b for b in core + flip if ok(b)]
    waves = {"0": ["DasBlinkinput_Das_Blinkinput"]}
    rest = [b for b in run if b != "DasBlinkinput_Das_Blinkinput"]
    for i in range(0, len(rest), 4):
        waves[str(i // 4 + 1)] = rest[i:i + 4]
    info = {r["board"]: {k: r[k] for k in ("set", "open_a", "open_b")} for r in rows}
    s = {"CORE": core, "FLIP": flip, "NO_INPUT": noin, "waves": waves, "info": info}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "sets.json").write_text(json.dumps(s, indent=1))
    print(json.dumps({"core": len(core), "flip": len(flip), "no_input": noin, "waves": {k: len(v) for k, v in waves.items()}}))


def run_group(cmd, cwd, limit, log):
    with open(log, "w") as f:
        p = subprocess.Popen(cmd, cwd=cwd, stdout=f, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            return p.wait(timeout=limit)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
            p.wait()
            return "timeout"


def run_board(b, load1):
    d = OUT / b
    if (d / "row.json").exists():
        return
    d.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cmd = ["taskset", "-c", CPUS, "uv", "run", "python", "-m", "router.search.place_search",
           str(PL / b / "input.kicad_pcb"), str(PL / b / "fixed.json"), str(d / "placed.kicad_pcb"),
           "--budget-s", str(BUDGET)]
    rc = run_group(cmd, ROOT, KILL_S, d / "search.out")
    row = {"rc": rc, "wall_s": round(time.time() - t0, 1), "load1": load1, "record": None}
    try:
        rec = json.loads((d / "search.out").read_text().strip().splitlines()[-1])
        (d / "record.json").write_text(json.dumps(rec))
        row["record"] = "record.json"
    except Exception as e:
        row["error"] = str(e)[:200]
    (d / "row.json").write_text(json.dumps(row))


def wave(ns):
    s = json.load(open(OUT / "sets.json"))
    for n in ns:
        boards = s["waves"][n]
        t = time.time()
        while float(open("/proc/loadavg").read().split()[0]) > LOAD_LIMIT and time.time() - t < 180:
            time.sleep(10)  # start only when the box is quiet (at most 3 min); the row still records the load
        load1 = float(open("/proc/loadavg").read().split()[0])
        with ThreadPoolExecutor(4) as ex:
            list(ex.map(lambda b: run_board(b, load1), boards))
        print(json.dumps({"wave": n, "boards": len(boards), "load1": load1}))


def one(b, d):
    sys.path.insert(0, str(ROOT))
    from eval import e2e
    sys.exit(e2e.main([str(PL / b / "input.kicad_pcb"), str(PL / b / "fixed.json"),
                       str(d / "placed.kicad_pcb"), str(d / "confirm/wd"), "--budget-s", "300", "--seed", "0"]))


def closed_boards():
    s = json.load(open(OUT / "sets.json"))
    out = []
    for b in s["CORE"] + s["FLIP"]:
        rj = OUT / b / "row.json"
        if rj.exists() and json.load(open(rj)).get("record"):
            rec = json.load(open(OUT / b / "record.json"))
            i = s["info"][b]
            if classify(rec, int(i["open_a"]), int(i["open_b"])) == "CLOSED":
                out.append(b)
    return out[:6]


def confirm():
    for b in closed_boards():
        d = OUT / b
        if (d / "confirm/row.json").exists():
            continue
        (d / "confirm").mkdir(exist_ok=True)
        t0 = time.time()
        rc = run_group(["taskset", "-c", CPUS, "uv", "run", "python", __file__, "_one", b, str(d)], ROOT,
                       CONFIRM_KILL_S, d / "confirm/out.log")
        (d / "confirm/row.json").write_text(json.dumps({"rc": rc, "wall_s": round(time.time() - t0, 1)}))
        print(json.dumps({"confirm": b, "rc": rc}))


def score():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import pool_open_stage as pos
    s = json.load(open(OUT / "sets.json"))
    out, core_rows, counts = [], [], {c: 0 for c in CLASSES}
    flipc = {c: 0 for c in CLASSES}
    for b in s["CORE"] + s["FLIP"]:
        i = s["info"][b]
        oa, ob = int(i["open_a"]), int(i["open_b"])
        r = {"board": b, "set": "CORE" if b in s["CORE"] else "FLIP", "open_a": oa, "open_b": ob}
        d = OUT / b
        if b in s["NO_INPUT"]:
            r["class"] = "NO INPUT"
        elif not (d / "row.json").exists():
            r["class"] = "NOT RUN"
        else:
            row = json.load(open(d / "row.json"))
            r.update(wall_s=row["wall_s"], load1=row["load1"])
            rec = json.load(open(d / "record.json")) if row.get("record") else None
            if rec is None:
                r["class"] = "NO-RECORD"
            else:
                tr = {t["setting"]: t for t in rec["trials"]}
                v0 = tr.get(STATE0, {}).get("value")
                vals = [(t["value"], t["setting"]) for t in rec["trials"] if t.get("value") is not None]
                r["s0_unconnected"] = v0[1] if v0 else None
                if vals:
                    bv, bn = min(vals, key=lambda x: tuple(x[0]))
                    r.update(best_trial=bn, best_unconnected=bv[1])
                r["returned"] = rec.get("returned")
                r["class"] = classify(rec, oa, ob)
                cj = d / "confirm/wd/row.json"
                if r["class"] == "CLOSED" and cj.exists():
                    r["confirm_open"] = pos.read_run(d / "confirm")["open"]
        loaded = (r.get("load1") or 0) > LOAD_LIMIT
        r["loaded"] = loaded
        if r["class"] in CLASSES:
            tgt = counts if r["set"] == "CORE" else flipc
            tgt[r["class"]] += 0 if loaded else 1
        out.append(r)
        if r["set"] == "CORE" and r["class"] in CLASSES:
            core_rows.append({"cls": r["class"], "loaded": loaded, "confirmed": r.get("confirm_open") == 0})
    w, n = word(core_rows)
    with open(OUT / "table.tsv", "w") as f:
        wr = csv.writer(f, delimiter="\t")
        wr.writerow(COLS + ["loaded"])
        for r in out:
            wr.writerow([r.get(c, "") for c in COLS] + [r["loaded"]])
    summ = {"word": w, "n": n, "counts": counts, "flip_counts": flipc,
            "loaded_core": [r["board"] for r in out if r["loaded"] and r["set"] == "CORE"],
            "confirm_rows": {r["board"]: r.get("confirm_open") for r in out if r["class"] == "CLOSED"}, "core_total": len(s["CORE"]),
            "confirmed": [r["board"] for r in out if r.get("confirm_open") == 0],
            "closed_unconfirmed": [r["board"] for r in out if r["class"] == "CLOSED" and r.get("confirm_open") != 0],
            "not_run": [r["board"] for r in out if r["class"] in ("NOT RUN", "NO INPUT")],
            "item0": json.load(open(OUT / "item0.json")) if (OUT / "item0.json").exists() else None}
    (OUT / "summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps({k: summ[k] for k in ("word", "n", "counts", "confirmed", "not_run")})[:1500])


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "sets":
        make_sets()
    elif a[0] == "wave":
        wave(a[1:])
    elif a[0] == "confirm":
        confirm()
    elif a[0] == "score":
        score()
    elif a[0] == "_one":
        one(a[1], Path(a[2]))
