"""E601 launcher: candidate fallback behind a switch (off by default in fallback_route; the launcher turns it on).
Per board and run: the pipeline's own pick (place_search budget 300, --v4 --wide --copper-contact, trial v21), then the
final route (v74, as E599). If that route is not clean (0 opens, 0 shorts, 0 DRC) and the switch is on, the other placed
candidates are final-routed in trial-value order (best first), stopping at the first clean one; if none is clean the best
(shorts, opens, drc) is kept. The big-part loop is OFF. Place_search's pick code is not changed: the losers' trial values
are read from its log (log["trials"]). Rows -> runs/e601/rows.jsonl, one per final route.
usage: uv run python router/e601_fallback_launch.py --dry | --go [--boards a,b] [--runs 3] [--no-fallback]"""
import argparse
import glob
import json
import os
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

OUT = ROOT / "runs/e601"
E599 = ROOT / "runs/e599"
BOARDS = ["kitspace_Driverino-Shield", "VariableGainAmplifier_AnalogFrontEnd", "iCE40-IO_ICE40-IO_Rev_A",
          "LiPoSensor_lipo_sensor", "kitspace_USB-C-Screen-Adapter-LDR6023SS", "FlashProgrammer_flash_programmer",
          "LED_port-status_LED_port-status", "TMC261-stepstick_TMC261-stepstick-v1.1"]
DRIVERINO = BOARDS[0]
DRIVERINO_SHAS = {"v4-spread2": "a6d8ef42", "spread3": "bfc18eaa", "spread0": "b950aa84", "icm4": "c22f1037"}
ROUTER = "fr-keepout-v74"
SEARCH_S = 300.0
WORKDIR = {"v4-spread2": "s0"}   # place_search keeps state 0 in work/s0
FALLBACK = False  # the switch: off by default; main() turns it on unless --no-fallback


def clean(r):
    return r["opens"] == 0 and not r["shorts"] and not r["drc"]


def badness(r):   # (shorts, opens, drc), lower is better; None counts as worst
    big = 10 ** 9
    return tuple(big if r.get(k) is None else r[k] for k in ("shorts", "opens", "drc"))


def trial_key(val):   # best trial value first, no value last
    return (1, ()) if val is None else (0, tuple(val))


def candidates(log, wd):
    """Placed candidates other than the returned one: [(name, dir, trial value)], best trial value first.
    A candidate is routable if place_search placed it (sha and a placed file, no 'same placement'/'P0 failed')."""
    res = []
    for e in log["trials"]:
        n = e["setting"]
        p = Path(wd) / WORKDIR.get(n, n) / "placed.kicad_pcb"
        if n == log["returned"] or "sha256" not in e or str(e.get("status", "")).startswith(("same placement", "P0 failed")):
            continue
        if p.is_file():
            res.append((n, p.parent, e.get("value")))
    return sorted(res, key=lambda c: trial_key(c[2]))


def fallback_route(board, run, lay_dir, log, wd, route_fn, emit, fallback=None):
    """Route the pick; fallback (switch) -> the others while not clean. Returns (kept row, rows)."""
    fb = FALLBACK if fallback is None else fallback
    vals = {e["setting"]: e.get("value") for e in log["trials"]}
    sha_of = {e["setting"]: e.get("sha256", "")[:8] for e in log["trials"]}
    rows = []

    def one(name, d, fired):
        r = route_fn(board, name, run, d)
        r = dict(r, board=board, run=run, candidate=name, layout_sha=sha_of.get(name) or r.get("layout_sha"),
                 trial_value=vals.get(name), router=r.get("router", ROUTER), kept=False, fallback_fired=fired)
        rows.append(r)
        return r

    first = one(log["returned"], lay_dir, False)
    kept = first
    if fb and not clean(first):
        for name, d, _ in candidates(log, wd):
            r = one(name, d, True)
            if clean(r):
                kept = r
                break
            if badness(r) < badness(kept):
                kept = r
    kept["kept"] = True
    for r in rows:
        r["fallback_fired"] = len(rows) > 1
        emit(r)
    return kept, rows


def real_route(board, name, run, d):
    from router import e597_loop_launch as E
    r = E.route(board, "FB-" + name, run, d, "e601", OUT, 0)
    return r


def gates(boards):
    """Return a list of problems (empty = go)."""
    bad = []
    for hb in glob.glob(str(ROOT / "runs/jobs/*/heartbeat")):
        jd = Path(hb).parent
        try:   # its own job: the one whose command is this launcher
            if "e601_fallback_launch" in (jd / "cmd.txt").read_text():
                continue
        except OSError:
            pass
        if time.time() - os.path.getmtime(hb) < 120:
            bad.append("another job is alive: " + jd.name)
    if DRIVERINO in boards:
        for n, s in DRIVERINO_SHAS.items():
            f = E599 / "pick" / DRIVERINO / "s0" / "work" / WORKDIR.get(n, n) / "placed.kicad_pcb"
            if not f.is_file():
                bad.append("missing " + str(f))
                continue
            from router.search import place_search as ps
            if not ps.sha(f).startswith(s):
                bad.append("sha differs for %s: %s != %s" % (n, ps.sha(f)[:8], s))
    return bad


def route_s_of(board):
    ts = []
    for f in ("pick_check.jsonl", "rows.jsonl"):
        p = E599 / f
        if p.is_file():
            for l in open(p):
                r = json.loads(l)
                if r.get("board") == board and r.get("route_s"):
                    ts.append(r["route_s"])
    return max(ts) if ts else 250


def dry(boards, runs):
    OUT.mkdir(parents=True, exist_ok=True)
    lines = ["# E601 plan (dry, no routes)", "",
             "Per board and run: placement pick (<= %d s, v4 wide, copper-contact, trial v21), final route v74 of the pick;"
             " if unclean, the other candidates in trial order until clean (<= 4 more routes). Serial, one process, no big-part loop."
             % SEARCH_S, "", "| board | rows min..max | route_s (record max) | ETA min..max per run |", "|---|---|---|---|"]
    tmin = tmax = 0
    for b in boards:
        rs = route_s_of(b)
        lo = SEARCH_S + rs
        hi = SEARCH_S + 4 * rs
        # Driverino pick unclean on all 3 runs but icm4 clean: ~2 routes in the typical case
        lines.append("| %s | %d..%d | %d | %.0f..%.0f min |" % (b, runs, runs * 4, rs, lo / 60, hi / 60))
        tmin += lo * runs
        tmax += hi * runs
    lines += ["", "Rows: %d min (all pick routes clean) .. %d max (all unclean, 4 fallback routes each); runs/e601/rows.jsonl."
              % (len(boards) * runs, len(boards) * runs * 5),
              "Serial ETA: %.1f h (best) .. %.1f h (worst); likely about %.1f h (unclean picks: ~2.5 routes)."
              % (tmin / 3600, tmax / 3600, (tmin + (tmax - tmin) * 0.4) / 3600),
              "", "Gates under --go (exit 2): another gpu-run job with a heartbeat newer than 2 min; a Driverino candidate sha"
              " differs from a6d8ef42, bfc18eaa, b950aa84, c22f1037 (read from runs/e599/pick/kitspace_Driverino-Shield/s0/work).",
              "Launch (not now; E579 job runs to ~23:30): tools/gpu-run e601 uv run python router/e601_fallback_launch.py --go"]
    (OUT / "plan.md").write_text("\n".join(lines) + "\n")
    bad = gates(boards)
    print(json.dumps({"plan": "runs/e601/plan.md", "boards": len(boards), "gate_problems_now": bad[:3]}))


def go(boards, runs, fallback):
    from router import e589_launch as L
    from router.search import place_search as ps
    os.environ["PCB_STAGES"] = "1"
    L.OUT = OUT
    R = ROOT / "runs/eval/joint-search-v5-place-v2-rs2-e12-pin40-r1/place-v2-rs2"
    rows_f = OUT / "rows.jsonl"
    rows_f.parent.mkdir(parents=True, exist_ok=True)
    done = {(json.loads(l)["board"], json.loads(l)["run"]) for l in open(rows_f)} if rows_f.is_file() else set()

    def emit(r):
        with open(rows_f, "a") as f:
            f.write(json.dumps(r) + "\n")
        print(json.dumps({k: r.get(k) for k in ("board", "run", "candidate", "trial_value", "opens", "shorts", "drc",
                                                 "route_s", "kept", "fallback_fired")}), flush=True)

    for b in boards:
        pl = next(R.glob(b[:12] + "*")) / "place"
        for run in range(runs):
            if (b, run) in done:
                continue
            wd = OUT / "pick" / b / ("r%d" % run)
            if wd.exists():
                shutil.rmtree(wd)
            wd.mkdir(parents=True)
            lay = wd / "placed.kicad_pcb"
            log = ps.search(str(pl / "input.kicad_pcb"), str(pl / "fixed.json"), str(lay), SEARCH_S, str(wd / "work"),
                            pair=True, copper_contact=True, v4=True, wide=True, trial_router="v21",
                            open_moves=False, pin_rows=False)
            (wd / "search.json").write_text(json.dumps(log))
            fallback_route(b, run, wd, log, wd / "work", real_route, emit, fallback)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--go", action="store_true")
    ap.add_argument("--boards", default="")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--no-fallback", action="store_true", help="switch off: only the pick is routed")
    a = ap.parse_args()
    boards = [b for b in BOARDS if not a.boards or b in a.boards.split(",")]
    if a.go:
        bad = gates(boards)
        if bad:
            print(json.dumps({"gate": "FAIL", "problems": bad}))
            sys.exit(2)
        go(boards, a.runs, not a.no_fallback)
    else:
        dry(boards, a.runs)


if __name__ == "__main__":
    main()
