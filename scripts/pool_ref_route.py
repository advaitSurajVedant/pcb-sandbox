"""pcb-ypc4 [measure]: route the HUMAN placement of the 22 open pool boards with the pinned router. Informational.

usage (from repo root):
  python3 scripts/pool_ref_route.py wave <n>      route wave n (1-8), 4 boards at a time, foreground
  python3 scripts/pool_ref_route.py table         write table.tsv and summary.json
  python3 scripts/pool_ref_route.py --route-only <board> <dir>   (internal: P0-skipped route + score of one board)
Output: runs/builder/pool-ref-route/<board>/<r1|r2>/{row.json, wd/}. No line, no step counted, no bar.
"""
import csv
import json
import shutil
import subprocess
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
B = ROOT / "runs/builder"
PL = B / "pl"
OUT = B / "pool-ref-route"
BT = B / "pool-open-stage/boards.tsv"
CPUS = "8-15,24-31"
PER_WAVE = 4
TIMEOUT_S = 560
V4 = {"pool31": (B / "pool-v2-route", B / "pool-v2-route-b"), "b6": (B / "pool-v2-b6/v4", B / "pool-v2-b6/v4b")}
REF_ROOTS = {"pool31": B / "pool-v2", "b6": B / "pool-v2-b6"}
COLS = ["board", "set", "ref_p0", "connections", "open_v4_a", "open_v4_b", "open_ref_r1", "open_ref_r2",
        "T2_v4_a", "T2_v4_b", "T2_ref_r1", "T2_ref_r2", "router_r1", "router_r2", "wall_s_r1", "wall_s_r2",
        "stage_ref_r1", "stage_ref_r2", "screen", "reading", "ref_vs_v4"]


# ---------------------------------------------------------------- pure reading (tested)

def reading(runs):
    """runs: one dict per ref route that was started: {"router": status or None, "open": int or None,
    "t0_ok": bool, "t1": int or None, "error": bool}. Returns NOT RUN, ERROR, ROUTER-BOUND, PLACEMENT-BOUND-ish
    marker: this function decides everything but the v4 side; see full_reading."""
    if not runs:
        return "NOT RUN"
    if any(r.get("error") or r.get("router") != "ok" or r.get("open") is None for r in runs):
        return "ERROR"
    if all(r["open"] >= 1 for r in runs):
        return "ROUTER-BOUND"
    if all(r["open"] == 0 and r.get("t0_ok") and not r.get("t1") for r in runs):
        return "COMPLETE"
    return "MIXED"


def full_reading(runs, open_a, open_b):
    r = reading(runs)
    if r == "COMPLETE":
        return "PLACEMENT-BOUND" if (open_a or 0) >= 1 and (open_b or 0) >= 1 else "MIXED"
    return r


def ref_vs_v4(open_ref, open_a, open_b):
    """For ROUTER-BOUND boards: smallest open_ref against the smallest of open_a, open_b."""
    lo_ref, lo_v4 = min(open_ref), min(open_a, open_b)
    return "fewer" if lo_ref < lo_v4 else ("equal" if lo_ref == lo_v4 else "more")


# ---------------------------------------------------------------- boards and waves

def pool_rows():
    with open(BT) as f:
        return list(csv.DictReader(f, delimiter="\t"))


def ref_p0(board, set_):
    v = None
    for root in REF_ROOTS.values():  # pool-v2 first, then pool-v2-b6 (as the lead's refp0.py)
        p = root / board / "row.json"
        if p.is_file():
            v = json.loads(p.read_text()).get("ref_p0")
            break
    if v is None:
        return None
    ok = v.get("P0_ok") if isinstance(v, dict) else v
    return "pass" if ok is True or ok == "PASS" else "fail"


def plan():
    """[(board, set, ref_p0)] pass boards first, then fail, each sorted by name."""
    rows = [(r["board"], r["set"], ref_p0(r["board"], r["set"])) for r in pool_rows()]
    ok = sorted(x for x in rows if x[2] == "pass")
    bad = sorted(x for x in rows if x[2] != "pass")
    return ok, bad


def wave_boards(n):
    ok, bad = plan()
    chunk = lambda xs: [xs[i:i + PER_WAVE] for i in range(0, len(xs), PER_WAVE)]
    pw, fw = chunk(ok), chunk(bad)
    r1 = pw + fw  # waves 1..len
    if n <= len(r1):
        return r1[n - 1], "r1"
    return pw[n - len(r1) - 1], "r2"


# ---------------------------------------------------------------- routing

def route_only(board, d):
    """P0 skipped: eval.e2e route() on the reference, scored by the same metrics call score() makes."""
    from eval import e2e, metrics
    d = Path(d)
    wd = d / "wd"
    wd.mkdir(parents=True, exist_ok=True)
    placed = PL / board / "reference.kicad_pcb"
    pin = {**e2e.INNER_ROUTER}
    row = {"scorer": e2e.SCORER, "evaluator": metrics.EVALUATOR,
           "inner_router": {k: pin[k] for k in e2e.PIN_KEYS}, "P0_ok": False, "ref_p0": "fail", "tiers": None}
    r = e2e.route(placed, wd, pin)
    routed = r.get("routed")
    row["router"] = {k: (str(v) if isinstance(v, Path) else v) for k, v in r.items()}
    if r.get("status") != "ok" or routed is None or not Path(routed).is_file():
        row["tiers"] = e2e.void_tiers(["error", "T0"], None, r.get("wall_s"), f"router {r.get('status')}")
    else:
        routed = Path(routed)
        for ext in e2e.PROJECT_EXTS:
            if placed.with_suffix(ext).exists() and not routed.with_suffix(ext).exists():
                shutil.copyfile(placed.with_suffix(ext), routed.with_suffix(ext))
        t = metrics.tiers(placed, routed, runtime_s=r.get("wall_s"))
        t["T5_length_mm"] = t["detail"].get("wirelength_mm")
        t["detail"] = {k: t["detail"][k] for k in e2e.DETAIL_KEYS if k in t["detail"]}
        row["tiers"] = t
    (wd / "row.json").write_text(json.dumps(row, indent=1, default=str))
    print(json.dumps({"router": row["router"].get("status"), "T2": row["tiers"].get("T2_legal_completion")}))


def run_one(board, set_, p0, r):
    d = OUT / board / r
    if (d / "row.json").exists():
        return board
    d.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    if p0 == "pass":
        cmd = ["taskset", "-c", CPUS, "uv", "run", "python", "-m", "eval.e2e", str(PL / board / "input.kicad_pcb"),
               str(PL / board / "fixed.json"), str(PL / board / "reference.kicad_pcb"), str(d / "wd")]
    else:
        cmd = ["taskset", "-c", CPUS, "uv", "run", "python", "scripts/pool_ref_route.py", "--route-only", board, str(d)]
    try:
        p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=TIMEOUT_S)
        try:
            row = json.loads(p.stdout.strip().splitlines()[-1])
        except Exception:
            row = {"error": (p.stderr or p.stdout)[-300:]}
    except subprocess.TimeoutExpired:
        (d / "cut").write_text(str(time.time() - t0))
        return board
    row["wall_s"] = round(time.time() - t0, 1)
    (d / "row.json").write_text(json.dumps(row))
    return board


def wave(n):
    boards, r = wave_boards(n)
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "loadavg.log", "a") as f:
        f.write(f"wave {n} {r} {time.strftime('%H:%M:%S')} {Path('/proc/loadavg').read_text().strip()}\n")
    with ThreadPoolExecutor(PER_WAVE) as ex:
        done = list(ex.map(lambda x: run_one(x[0], x[1], x[2], r), boards))
    print(json.dumps({"wave": n, "run": r, "boards": done}))


# ---------------------------------------------------------------- table

def read_ref(board, r):
    """Reading record of one ref route (None = not started / cut)."""
    import pool_open_stage as pos
    d = OUT / board / r
    if not (d / "row.json").is_file():
        return None
    rec = pos.read_run(d)
    wj = d / "wd/row.json"
    full = json.loads(wj.read_text()) if wj.is_file() else {}
    t = full.get("tiers") or {}
    rt = full.get("router") or {}
    status = rt.get("status") if isinstance(rt, dict) else None
    return {"router": status, "open": rec["open"], "t0_ok": t.get("T0_integrity_ok"), "t1": t.get("T1_shorts"),
            "error": bool(json.loads((d / "row.json").read_text()).get("error")) or not full,
            "T2": t.get("T2_legal_completion"), "router_wall_s": rt.get("wall_s") if isinstance(rt, dict) else None,
            "P0_ok_now": full.get("P0_ok"), "rec": rec}


def v4_side(set_, board):
    out = []
    for folder in V4[set_]:
        wj = folder / board / "wd/row.json"
        if wj.is_file():
            t = json.loads(wj.read_text()).get("tiers") or {}
            out.append((t.get("detail", {}).get("unconnected_legal"), t.get("T2_legal_completion"),
                        t.get("detail", {}).get("required")))
        else:
            out.append((None, None, None))
    return out


def table():
    import pool_open_stage as pos
    ok, bad = plan()
    scr = {r["board"]: r for r in pool_rows()}
    rows, cnt = [], Counter()
    for board, set_, p0 in ok + bad:
        (oa, ta, ca), (ob, tb, cb) = v4_side(set_, board)
        refs = {r: read_ref(board, r) for r in ("r1", "r2")}
        runs = [x for x in refs.values() if x]
        opens = [x["open"] for x in runs if x["open"] is not None]
        rd = full_reading(runs, oa, ob)
        row: dict = {"board": board, "set": set_, "ref_p0": p0, "connections": ca or cb, "open_v4_a": oa, "open_v4_b": ob,
               "screen": scr[board]["screen"], "reading": rd,
               "ref_vs_v4": ref_vs_v4(opens, oa, ob) if rd == "ROUTER-BOUND" and oa is not None and ob is not None else ""}
        for r, x in refs.items():
            row["open_ref_" + r] = "NOT RUN" if x is None else x["open"]
            row["T2_ref_" + r] = "" if x is None else x["T2"]
            row["router_" + r] = "" if x is None else x["router"]
            row["wall_s_" + r] = "" if x is None else x["router_wall_s"]
            row["stage_ref_" + r] = "" if x is None else pos.classify(x["rec"])[0]
        row["T2_v4_a"], row["T2_v4_b"] = ta, tb
        if any(x and x["P0_ok_now"] is False and p0 == "pass" for x in refs.values()):
            row["ref_p0"] = "REF-P0-FAIL-NOW"
        rows.append(row)
        cnt[(rd, row["ref_p0"], set_)] += 1
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "table.tsv", "w", newline="") as f:
        w = csv.DictWriter(f, COLS, delimiter="\t", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    by = lambda key: dict(Counter(r[key] for r in rows if True))
    rb = [r for r in rows if r["reading"] == "ROUTER-BOUND"]
    summary = {
        "informational": True,
        "boards": len(rows),
        "reading": by("reading"),
        "reading_by_ref_p0": {p: dict(Counter(r["reading"] for r in rows if r["ref_p0"] == p))
                              for p in sorted({r["ref_p0"] for r in rows})},
        "reading_by_set": {s: dict(Counter(r["reading"] for r in rows if r["set"] == s))
                           for s in sorted({r["set"] for r in rows})},
        "v19_incomplete_screen_boards": sum(r["screen"] == "INCOMPLETE" for r in rows),
        "v19_incomplete_read_router_bound": sum(r["screen"] == "INCOMPLETE" and r["reading"] == "ROUTER-BOUND"
                                                for r in rows),
        "stage_ref_router_bound": dict(Counter(s for r in rb for s in (r["stage_ref_r1"], r["stage_ref_r2"])
                                               if s and s != "")),
        "ref_vs_v4_router_bound": dict(Counter(r["ref_vs_v4"] for r in rb)),
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary)[:1500])


def main(argv):
    if argv[:1] == ["--route-only"]:
        return route_only(argv[1], argv[2])
    if argv[:1] == ["wave"]:
        return wave(int(argv[1]))
    if argv[:1] == ["table"]:
        return table()
    print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
