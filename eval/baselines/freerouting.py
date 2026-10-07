"""Freerouting 2.4.1 baseline as a candidate: input .kicad_pcb -> routed .kicad_pcb within a wall-clock budget.

Steps: KiCad 9.0.8 exports Specctra DSN; tools/freerouting routes it headless (single optimizer thread, so runs
are reproducible); KiCad imports the SES, puts footprints back where they were (the session's placement is
rounded to 0.1 um, which integrity would flag), refills every zone and saves. If Freerouting writes no session in
time, the output is the unrouted input (a legal board with T2 = 0), never a partial file. The seed argument is
recorded only: Freerouting has no seed, and with one thread it is deterministic when it finishes before its
timeout (checked in eval/tests/test_baseline.py); a timed-out run depends on machine speed.

Time: the budget minus an import reserve (15 %, at least 20 s) is Freerouting's hard limit. Its own
`--router.job_timeout` (HH:MM:SS) is set GRACE earlier: Freerouting checks it during a pass, stops, and writes the
session it has (measured on kit-dev: 60 s timeout -> session saved after 70 s).

CLI: python3 -m eval.baselines.freerouting <input.kicad_pcb> <output.kicad_pcb> --budget <s> [--seed n]
Prints one JSON line (phases, times, Freerouting's final score line); details in <output dir>/fr-work/.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import time
from pathlib import Path

from eval import kicad_py

ROOT = Path(__file__).resolve().parent.parent.parent
FREEROUTING = ROOT / "tools" / "freerouting"
THREADS = 1
RESERVE_FRACTION, RESERVE_MIN_S = 0.15, 20.0  # budget kept for SES import, zone refill and save
GRACE_FRACTION, GRACE_MIN_S = 0.2, 15.0        # Freerouting's own timeout this much before the hard kill
_SCORE = re.compile(r"final score: ([0-9.]+) \((\d+) unrouted and (\d+) violations\)")


def _hms(s: float) -> str:
    s = max(1, int(s))
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"


def plan(budget_s: float, elapsed_s: float) -> tuple[float, int]:
    """(hard limit for the Freerouting process, its job_timeout) in seconds from now."""
    left = budget_s - elapsed_s - max(RESERVE_MIN_S, RESERVE_FRACTION * budget_s)
    return left, int(left - max(GRACE_MIN_S, GRACE_FRACTION * left))


def route(inp, out, budget_s: float, seed: int = 0) -> dict:
    t0 = time.monotonic()
    inp, out = Path(inp).resolve(), Path(out).resolve()
    work = out.parent / "fr-work"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    board = work / "board.kicad_pcb"
    shutil.copyfile(inp, board)
    for ext in (".kicad_pro", ".kicad_dru"):
        if inp.with_suffix(ext).exists():
            shutil.copyfile(inp.with_suffix(ext), board.with_suffix(ext))
    info: dict = {"baseline": "freerouting-2.4.1", "threads": THREADS, "seed": seed, "budget_s": budget_s}
    dsn, ses = work / "board.dsn", work / "board.ses"
    kicad_py.run("export-dsn", board, dsn)
    info["export_s"] = round(time.monotonic() - t0, 2)
    left, job_timeout = plan(budget_s, time.monotonic() - t0)
    info["freerouting_cap_s"], info["job_timeout_s"] = round(left, 1), job_timeout
    if job_timeout >= 5:
        cmd = [str(FREEROUTING), "-de", str(dsn), "-do", str(ses), "-mt", str(THREADS),
               f"--router.job_timeout={_hms(job_timeout)}"]
        t1 = time.monotonic()
        with open(work / "freerouting.log", "w") as log:
            try:
                subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, timeout=left, cwd=work)
                info["freerouting_exit"] = "ok"
            except subprocess.TimeoutExpired:
                info["freerouting_exit"] = "killed"
        info["freerouting_s"] = round(time.monotonic() - t1, 2)
        scores = _SCORE.findall((work / "freerouting.log").read_text(errors="replace"))
        if scores:
            info["fr_final"] = {"score": float(scores[-1][0]), "unrouted": int(scores[-1][1]),
                                "violations": int(scores[-1][2])}
    if ses.exists() and ses.stat().st_size > 0:
        res = kicad_py.run("import-ses", board, ses, out)
        info["import"] = {k: v for k, v in res.items() if k != "ok"}
        info["output"] = "routed"
    else:
        kicad_py.run("resave", board, out)
        info["output"] = "unrouted (no session)"
    out.with_suffix(".kicad_prl").unlink(missing_ok=True)
    info["total_s"] = round(time.monotonic() - t0, 2)
    return info


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("--budget", type=float, required=True)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    print(json.dumps(route(a.input, a.output, a.budget, a.seed)))
