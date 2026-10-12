"""pcb-0m6o [measure]: do the pool boards that hit the router's 300 s limit close at budget_s 540? Informational.

usage (python3 for sets/score/summary, uv run python for one/wave):
  python3 scripts/pool_time.py sets                 write sets.json (CORE, EDGE, CHECK, waves) from boards.tsv
  uv run python scripts/pool_time.py wave N         route wave N (4 boards at a time, taskset, foreground)
  python3 scripts/pool_time.py score                write table.tsv and summary.json from what exists
No router edit: eval.e2e with the pin (fr-keepout v21, f5d8428), --budget-s 540, seed 0; the only change is that the
process is killed at 585 s instead of 540 s (row NO-ROUTE, not closed).
"""
import csv
import hashlib
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
B = ROOT / "runs/builder"
OUT = B / "pool-time"
BOARDS = B / "pool-open-stage/boards.tsv"
POOL = B / "pool-v2"
PL = B / "pl"
CPUS = "8-15,24-31"
BUDGET = 540
KILL_S = 585
BUDGET_WALL_S = 490.0  # BUDGET stage at 540: Freerouting limit hit, or wall at least this
ROUTE_A = {"pool31": B / "pool-v2-route", "b6": B / "pool-v2-b6/v4"}
LOAD_LIMIT = 8.0
COLS = ["board", "set", "placed_sha256", "sha_equal_route_a", "open_a", "open_b", "stage_a", "stage_b", "open_540",
        "stage_540", "wall_s", "T2_540", "drc_errors_540", "load1", "loaded", "closed", "below_band", "note"]


def word(core_rows):
    """core_rows: dicts with closed, below_band, loaded (bools), routed (bool). Word rule fixed in the spec."""
    rows = [r for r in core_rows if r.get("routed") and not r.get("loaded")]
    n = len(rows)
    if n < 4:
        return "CUT", n
    closed = sum(bool(r["closed"]) for r in rows)
    below = sum(bool(r["below_band"]) for r in rows)
    if closed >= 3:
        return "TIME-CLOSES", n
    need = 4 if n >= 6 else n
    if closed <= 2 and below >= need:
        return "TIME-PARTLY", n
    return "TIME-NO", n


def make_sets():
    rows = list(csv.DictReader(open(BOARDS), delimiter="\t"))
    rows.sort(key=lambda r: r["board"])
    core = [r["board"] for r in rows if r["budget_both"] == "True"]
    edge = [r["board"] for r in rows if (r["stage_a"] == "BUDGET") != (r["stage_b"] == "BUDGET")
            and int(r["open_a"]) > 0 and int(r["open_b"]) > 0]
    chk = [r["board"] for r in rows if r["stage_a"] == "FR-STOP" and r["stage_b"] == "FR-STOP"][:4]
    info = {r["board"]: r for r in rows}
    s = {"CORE": core, "EDGE": edge, "CHECK": chk,
         "waves": {"1": core[:4], "2": core[4:] + edge[: 4 - len(core[4:])], "3": chk},
         "set_of": {b: n for n, l in (("CORE", core), ("EDGE", edge), ("CHECK", chk)) for b in l},
         "info": {b: {k: info[b][k] for k in ("set", "open_a", "open_b", "stage_a", "stage_b")}
                  for b in core + edge + chk}}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "sets.json").write_text(json.dumps(s, indent=1))
    print(json.dumps({k: (len(v) if k in ("CORE", "EDGE", "CHECK") else v) for k, v in s.items()
                      if k in ("CORE", "EDGE", "CHECK", "waves")})[:1500])


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def one(b):
    """Child: eval.e2e with the kill at 585 s."""
    sys.path.insert(0, str(ROOT))
    from eval import e2e
    orig = e2e.run_command
    e2e.run_command = lambda cmd, cwd, limit_s, log: orig(cmd, cwd, KILL_S, log)
    d = OUT / b
    sys.exit(e2e.main([str(PL / b / "input.kicad_pcb"), str(PL / b / "fixed.json"),
                       str(POOL / b / "placed.kicad_pcb"), str(d / "wd"),
                       "--budget-s", str(BUDGET), "--seed", "0"]))


def run_board(b, load1):
    d = OUT / b
    if (d / "row.json").exists():
        return
    d.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    p = subprocess.run(["taskset", "-c", CPUS, "uv", "run", "python", __file__, "_one", b], cwd=ROOT,
                       capture_output=True, text=True, timeout=KILL_S + 120)
    try:
        row = json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:
        row = {"error": (p.stderr or p.stdout)[-300:]}
    row["wall_s"] = round(time.time() - t0, 1)
    row["load1"] = load1
    (d / "row.json").write_text(json.dumps(row))


def wave(n):
    boards = json.load(open(OUT / "sets.json"))["waves"][n]
    load1 = float(open("/proc/loadavg").read().split()[0])
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda b: run_board(b, load1), boards))
    print(json.dumps({"wave": n, "boards": len(boards), "load1": load1}))


def stage(wd, wall):
    import pool_open_stage as pos
    rec = pos.read_run(wd.parent)
    if rec["open"] is None:
        return "NOT READ", rec
    if rec["open"] == 0:
        return "NOT OPEN", rec
    if rec["fr_stop"] == "LIMIT" or (rec["wall_s"] or 0) >= BUDGET_WALL_S:
        return "BUDGET", rec
    if rec["fr_stop"] == "OWN" and (rec["fr_unconnected"] or 0) > 0:
        return "FR-STOP", rec
    if rec["fr_unconnected"] is not None and rec["fr_unconnected"] < rec["open"]:
        return "DELETED", rec
    return "OTHER", rec


def score():
    s = json.load(open(OUT / "sets.json"))
    out, core_rows = [], []
    for b in s["CORE"] + s["EDGE"] + s["CHECK"]:
        d, info = OUT / b, s["info"][b]
        rj = d / "row.json"
        placed = POOL / b / "placed.kicad_pcb"
        ra = ROUTE_A[info["set"]] / b / "wd/placed.kicad_pcb"
        rec = {"board": b, "set": s["set_of"][b], "placed_sha256": sha(placed),
               "sha_equal_route_a": ra.exists() and sha(ra) == sha(placed),
               "open_a": int(info["open_a"]), "open_b": int(info["open_b"]),
               "stage_a": info["stage_a"], "stage_b": info["stage_b"], "note": ""}
        if not rj.exists():
            rec.update(stage_540="NOT RUN", note="no row")
            out.append(rec)
            if rec["set"] == "CORE":
                core_rows.append({"routed": False})
            continue
        row = json.load(open(rj))
        wd = d / "wd"
        st, r = stage(wd, row.get("wall_s"))
        ok = row.get("router") == "ok" and r["open"] is not None and not row.get("error")
        rec.update(open_540=r["open"] if ok else None, stage_540=st if ok else "NO-ROUTE", wall_s=row.get("wall_s"),
                   T2_540=row.get("T2"), drc_errors_540=row.get("T3"), load1=row.get("load1"),
                   loaded=(row.get("load1") or 0) > LOAD_LIMIT)
        lo = min(rec["open_a"], rec["open_b"])
        rec["closed"] = bool(ok and r["open"] == 0 and row.get("T2") == 1)
        rec["below_band"] = bool(ok and r["open"] < lo)
        if not ok:
            rec["note"] = "router=%s %s" % (row.get("router"), str(row.get("error", ""))[:60])
        out.append(rec)
        if rec["set"] == "CORE":
            core_rows.append({"routed": ok, "loaded": rec["loaded"], "closed": rec["closed"],
                              "below_band": rec["below_band"]})
    with open(OUT / "table.tsv", "w") as f:
        w = csv.DictWriter(f, COLS, delimiter="\t", restval="")
        w.writeheader()
        w.writerows(out)
    wd_, n = word(core_rows)
    edge = [r for r in out if r["set"] == "EDGE" and r.get("open_540") is not None and not r.get("loaded")]
    chk = [r for r in out if r["set"] == "CHECK" and r.get("open_540") is not None]
    core = [r for r in out if r["set"] == "CORE"]
    summ = {"informational": True, "word": wd_, "n_core_counted": n, "core": len(s["CORE"]), "edge": len(s["EDGE"]),
            "check": len(s["CHECK"]),
            "core_closed": sum(bool(r.get("closed")) for r in core),
            "core_below_band": sum(bool(r.get("below_band")) for r in core),
            "core_still_budget": sum(r.get("stage_540") == "BUDGET" for r in core),
            "edge_closed": sum(bool(r.get("closed")) for r in edge), "edge_n": len(edge),
            "check_outside_band": [r["board"] for r in chk
                                   if not (min(r["open_a"], r["open_b"]) <= r["open_540"] <= max(r["open_a"], r["open_b"]))],
            "loaded": [r["board"] for r in out if r.get("loaded")],
            "sha_unequal": [r["board"] for r in out if not r["sha_equal_route_a"]],
            "open_540": {r["board"]: r.get("open_540") for r in out}}
    (OUT / "summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps({k: v for k, v in summ.items() if k != "open_540"})[:1500])


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "sets":
        make_sets()
    elif c == "wave":
        wave(sys.argv[2])
    elif c == "_one":
        one(sys.argv[2])
    elif c == "score":
        score()
