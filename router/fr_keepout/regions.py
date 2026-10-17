"""fr-regions (opt-in `--fr-regions`, large boards only): route a board's nets region by region in parallel
Freerouting processes, then let the normal full pass route the crossing nets and the leftovers around the regions'
wires (fixed), as `--fr-staged` does with its stage 1. split() is pure; run() does the processes.
"""
from __future__ import annotations

import json
import statistics
import subprocess
import time
from pathlib import Path

from eval import kicad_py
from eval.baselines import freerouting as base
from router.fr_keepout import staged

ENABLED = False
MIN_PADS = 250        # boards with this many pads or fewer are skipped
MARGIN_MM = 2.0       # a net belongs to a region only when all its pads are this far inside it
PROCS = 4
CAP_FRACTION = 0.45   # of the router budget
MIN_JOB_S = 20.0

_DUMP = """
import json, sys
import pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
nets, n = {}, 0
for fp in b.GetFootprints():
    for p in fp.Pads():
        n += 1
        nm = p.GetNetname()
        if nm:
            q = p.GetPosition()
            nets.setdefault(nm, []).append((q.x / 1e6, q.y / 1e6))
print(json.dumps({"pads": n, "nets": nets}))
"""


def pad_dump(board) -> dict:
    p = subprocess.run([kicad_py.KICAD_PYTHON, "-c", _DUMP, str(board)], capture_output=True, text=True, timeout=120)
    return json.loads(p.stdout.strip().splitlines()[-1])


def split(nets: dict, margin: float = MARGIN_MM) -> dict:
    """nets {name: [(x, y), ...]} -> {"cut": (cx, cy), "regions": [set x4], "crossing": set}.
    Every net with a pad is in exactly one of the four regions or in `crossing`."""
    cents = {n: (sum(p[0] for p in ps) / len(ps), sum(p[1] for p in ps) / len(ps)) for n, ps in nets.items() if ps}
    if not cents:
        return {"cut": None, "regions": [set() for _ in range(4)], "crossing": set()}
    cx = statistics.median(c[0] for c in cents.values())
    cy = statistics.median(c[1] for c in cents.values())
    regions, crossing = [set() for _ in range(4)], set()
    for n, ps in nets.items():
        if not ps:
            continue
        xs = {0 if p[0] <= cx - margin else 1 if p[0] >= cx + margin else -1 for p in ps}
        ys = {0 if p[1] <= cy - margin else 1 if p[1] >= cy + margin else -1 for p in ps}
        if len(xs) == 1 and len(ys) == 1 and -1 not in xs and -1 not in ys:
            regions[2 * ys.pop() + xs.pop()].add(n)
        else:
            crossing.add(n)
    return {"cut": (cx, cy), "regions": regions, "crossing": crossing}


def run(text: str, sp: dict, work: Path, cap_s: float, no_fanout: bool) -> tuple[str, dict]:
    """Route each region in its own process at the same time. -> (merged SES text or "", info)."""
    info: dict = {"regions": 4, "nets_per_region": [len(r) for r in sp["regions"]], "crossing_nets": len(sp["crossing"]),
                  "cut_mm": [round(v, 2) for v in sp["cut"]], "cap_s": round(cap_s, 1), "procs": PROCS}
    t0 = time.monotonic()
    job = int(cap_s - max(base.GRACE_MIN_S, base.GRACE_FRACTION * cap_s))
    if job < MIN_JOB_S:
        info["skipped"] = "time"
        return "", info
    runs = []
    for i, keep in enumerate(sp["regions"]):
        if not keep:
            continue
        dsn, ses, log = work / f"region{i}.dsn", work / f"region{i}.ses", work / f"freerouting-region{i}.log"
        dsn.write_text(staged.only_nets(text, keep))
        cmd = [str(base.FREEROUTING), "-de", str(dsn), "-do", str(ses), "-mt", str(base.THREADS),
               f"--router.job_timeout={base._hms(job)}"]
        if no_fanout:
            cmd.append("--router.fanout.enabled=false")
        lf = open(log, "w")
        runs.append((i, subprocess.Popen(cmd, stdout=lf, stderr=subprocess.STDOUT, cwd=work), ses, log, lf))
    unrouted: dict = {}
    for i, pr, ses, log, lf in runs:
        try:
            pr.wait(timeout=max(1.0, cap_s - (time.monotonic() - t0)))
        except subprocess.TimeoutExpired:
            pr.kill()
            pr.wait()
            info.setdefault("killed", []).append(i)
        lf.close()
        sc = base._SCORE.findall(log.read_text(errors="replace"))
        unrouted[i] = int(sc[-1][1]) if sc else None
    info["unrouted_per_region"] = [unrouted.get(i) for i in range(4)]
    merged = ""
    for i, _, ses, _, _ in runs:
        if ses.exists() and ses.stat().st_size > 0:
            t = ses.read_text()
            merged = t if not merged else staged.merge_ses(merged, t)
    info["s"] = round(time.monotonic() - t0, 1)
    return merged, info
