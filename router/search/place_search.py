"""joint-search v2, place mode (pcb-bq5): choose among placer settings by the pinned router's result.

    python -m router.search.place_search INPUT.kicad_pcb FIXED.json OUT.kicad_pcb --budget-s N

State 0 = the registered placement-v4 placer's output (router/candidates/placement.json flags). Place move
"re-place" = the same placer at another setting (SETTINGS, fixed before any table). Value of a state = the pinned
inner router's result on that placement as router.search.loop.value gives it: (shorts, unconnected, errors),
smaller wins; a state is kept only if strictly better than the best so far (a tie stays with the earlier state).
OUT is the chosen placement exactly as the placer wrote it (no tracks, no vias). Nothing under router/place/ or
router/fr_keepout/ is edited.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MARGIN_S = 25.0          # kept at the end (copy, bookkeeping)
VALUE_EST_S = 20.0       # value() of a state, until measured
PLACER_BUDGET_S = 300.0
# placer settings, fixed before the table: (name, --spread). State 0 is the registered one (channel 1, spread 2).
STATE0 = ("v4-spread2", 2.0)
SETTINGS = [("spread0", 0.0), ("spread3", 3.0), ("spread1", 1.0)]  # at most 3 trials: 4 settings in all
CHANNEL = 1.0
# copy of eval.e2e.INNER_ROUTER (a test compares them)
INNER_ROUTER = {
    "name": "fr-keepout v21", "commit": "f5d8428", "eval_commit": "cce1b7c", "budget_s": 300.0, "seed": 0,
    "command": ["uv", "run", "python", "-m", "router.fr_keepout", "{input}", "{output}", "{budget_s}", "{seed}"],
}


def better(a, b) -> bool:
    """a strictly better than b (tuples (shorts, unconnected, errors); None = no value)."""
    return a is not None and (b is None or tuple(a) < tuple(b))


def trial_fits(left_s: float, longest_route_s: float, value_s: float = VALUE_EST_S) -> bool:
    """A trial starts only if the time left covers the longest routing seen plus its value plus the margin."""
    return left_s >= longest_route_s + value_s + MARGIN_S


def sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _run(cmd, cwd, limit_s: float, log: Path) -> tuple[str, float]:
    t0 = time.monotonic()
    env = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}
    with open(log, "w") as f:
        p = subprocess.Popen(cmd, cwd=cwd, stdout=f, stderr=subprocess.STDOUT, start_new_session=True, env=env)
        try:
            rc = p.wait(timeout=max(limit_s, 1.0))
            st = "ok" if rc == 0 else f"exit {rc}"
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
            p.wait()
            st = "timeout"
    return st, time.monotonic() - t0


def place_with(inp: Path, fixed: Path, out: Path, spread: float, log: Path, limit_s: float = PLACER_BUDGET_S) -> bool:
    cmd = [sys.executable, "-m", "router.place.placer", str(inp), str(fixed), str(out),
           "--budget-s", f"{PLACER_BUDGET_S:g}", "--channel", f"{CHANNEL:g}", "--spread", f"{spread:g}"]
    st, _ = _run(cmd, ROOT, max(1.0, min(PLACER_BUDGET_S, limit_s)), log)
    return st == "ok" and out.is_file()


def route_value(placed: Path, work: Path, limit_s: float, deadline: float, router_fn=None, value_fn=None) -> dict:
    """Route `placed` with the pinned router (killed at limit_s), then value(). {"status","route_s","value","value_s"}."""
    work.mkdir(parents=True, exist_ok=True)
    routed = work / "routed.kicad_pcb"
    routed.unlink(missing_ok=True)
    if router_fn is None:
        fill = {"input": str(placed), "output": str(routed), "budget_s": f"{INNER_ROUTER['budget_s']:g}",
                "seed": str(INNER_ROUTER["seed"])}
        cmd = [str(a).format(**fill) for a in INNER_ROUTER["command"]]
        st, s = _run(cmd, ROOT, min(limit_s, INNER_ROUTER["budget_s"]), work / "router.log")
    else:
        st, s = router_fn(placed, routed, limit_s)
    r = {"status": st, "route_s": round(s, 1), "value": None, "value_s": 0.0}
    if st != "ok" or not routed.is_file():
        return r
    t0 = time.monotonic()
    if value_fn is None:
        from router.search import loop
        (work / "val").mkdir(exist_ok=True)
        v = loop.value(routed, placed, work / "val", deadline)
        r["value"] = list(v["v"])
    else:
        r["value"] = list(value_fn(routed, placed, deadline))
    r["value_s"] = round(time.monotonic() - t0, 1)
    return r


def _copy(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    pro = Path(src).with_suffix(".kicad_pro")
    if pro.exists():
        shutil.copyfile(pro, Path(dst).with_suffix(".kicad_pro"))


def search(inp, fixed, out, budget_s: float, work=None, router_fn=None, value_fn=None, place_fn=None) -> dict:
    t0 = time.monotonic()
    inp, fixed, out = Path(inp).resolve(), Path(fixed).resolve(), Path(out).resolve()
    wd = Path(work).resolve() if work else out.parent / (out.stem + ".ps-work")
    if wd.exists():
        shutil.rmtree(wd)
    wd.mkdir(parents=True)
    end = t0 + budget_s - MARGIN_S
    place = place_fn or place_with

    def limit() -> float:   # kill limit of a placer call: min(300, seconds left until end), at least 1 s
        return max(1.0, min(PLACER_BUDGET_S, end - time.monotonic()))
    log = {"router": "joint-search", "version": 2, "mode": "place", "budget_s": budget_s, "trials": []}
    cands = []   # (name, path)
    s0 = wd / "s0" / "placed.kicad_pcb"
    s0.parent.mkdir()
    if not place(inp, fixed, s0, STATE0[1], wd / "s0" / "placer.log", limit()):
        log["error"] = "state 0 failed"
        print(json.dumps(log))
        sys.exit(3)
    _copy(s0, out)           # a legal answer exists from now on
    cands.append((STATE0[0], s0))
    seen = {sha(s0): STATE0[0]}
    for name, sp in SETTINGS:
        d = wd / name
        d.mkdir()
        p = d / "placed.kicad_pcb"
        if time.monotonic() > end:
            log["trials"].append({"setting": name, "status": "no time to place"})
            continue
        if not place(inp, fixed, p, sp, d / "placer.log", limit()):
            log["trials"].append({"setting": name, "status": "placer failed"})
            continue
        h = sha(p)
        if h in seen:
            log["trials"].append({"setting": name, "status": "same placement as " + seen[h]})
            continue
        seen[h] = name
        cands.append((name, p))
    best_name, best_val = cands[0][0], None
    longest, vlongest = 0.0, VALUE_EST_S
    s0_ok = False
    for i, (name, p) in enumerate(cands):
        left = end - time.monotonic()
        if i > 0 and (not s0_ok or not trial_fits(left, longest, vlongest)):
            log["trials"].append({"setting": name, "status": "no time" if s0_ok else "state 0 has no value"})
            continue
        r = route_value(p, wd / name, left, end, router_fn, value_fn)
        longest = max(longest, r["route_s"])
        if r["value_s"]:
            vlongest = max(vlongest, r["value_s"])
        log["trials"].append({"setting": name, "status": r["status"], "route_s": r["route_s"],
                              "value": r["value"], "value_s": r["value_s"]})
        if i == 0:
            s0_ok = r["value"] is not None
            if s0_ok:
                best_val = r["value"]
                if tuple(best_val) == (0, 0, 0):
                    break
            continue
        if better(r["value"], best_val):
            best_name, best_val = name, r["value"]
            _copy(p, out)
    log.update(returned=best_name, value=best_val, seconds=round(time.monotonic() - t0, 1), out_sha=sha(out))
    return log


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("fixed")
    ap.add_argument("out")
    ap.add_argument("--budget-s", type=float, default=300.0)
    ap.add_argument("--work", default=None)
    a = ap.parse_args(argv)
    log = search(a.input, a.fixed, a.out, a.budget_s, a.work)
    print(json.dumps(log))
    return 0


if __name__ == "__main__":
    sys.exit(main())
