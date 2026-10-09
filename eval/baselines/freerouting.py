"""Freerouting baseline as a candidate: input .kicad_pcb -> routed .kicad_pcb within a wall-clock budget.

Steps: KiCad 9.0.8 exports Specctra DSN; tools/freerouting routes it headless (single optimizer thread, so runs
are reproducible); KiCad imports the SES, puts footprints back where they were (the session's placement is
rounded to 0.1 um, which integrity would flag), refills every zone and saves. If Freerouting writes no session in
time, the output is the unrouted input (a legal board with T2 = 0), never a partial file. The seed argument is
recorded only: Freerouting has no seed, and with one thread it is deterministic when it finishes before its
timeout (checked in eval/tests/test_baseline.py); a timed-out run depends on machine speed.

Version (e5): --fr-version, else $PCB_FREEROUTING_VERSION, else 2.4.1 (VERSIONS lists the approved builds). The
adapter always pins it for tools/freerouting (PCB_FREEROUTING_VERSION in the child's environment, so each version
keeps its own settings folder runs/freerouting/v<version>/) and fails closed if the log names another version.

Time: the budget minus an import reserve (15 %, at least 20 s) is Freerouting's hard limit. Its own
`--router.job_timeout` (HH:MM:SS) is set GRACE earlier: Freerouting checks it during a pass, stops, and writes the
session it has (measured on kit-dev: 60 s timeout -> session saved after 70 s). Since e5, --fanout-timeout also
gives the fanout stage that limit (`--router.fanout.timeout`, both versions read it; Freerouting's fanout budget
is otherwise 10 s per pin per pass); it is off by default, so 2.4.1 keeps its e4 command (command()).
The hard limit keeps every run under the budget, so under 300 s on every suite.

CLI: python3 -m eval.baselines.freerouting <input.kicad_pcb> <output.kicad_pcb> --budget <s> [--seed n]
     [--fr-version 2.4.1|2.5.0] [--fanout-timeout]
Prints one JSON line (phases, times, Freerouting's final score line); details in <output dir>/fr-work/.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

from eval import kicad_py

ROOT = Path(__file__).resolve().parent.parent.parent
FREEROUTING = ROOT / "tools" / "freerouting"
THREADS = 1
VERSIONS = ("2.4.1", "2.5.0")                  # approved builds (program.md); 2.4.1 is the default
DEFAULT_VERSION = "2.4.1"
RESERVE_FRACTION, RESERVE_MIN_S = 0.15, 20.0  # budget kept for SES import, zone refill and save
GRACE_FRACTION, GRACE_MIN_S = 0.2, 15.0        # Freerouting's own timeout this much before the hard kill
_SCORE = re.compile(r"final score: ([0-9.]+) \((\d+) unrouted and (\d+) violations\)")
_VERSION = re.compile(r"Freerouting v(\d+\.\d+\.\d+)")


def version(requested: str | None = None) -> str:
    """The Freerouting version to run: the argument, else $PCB_FREEROUTING_VERSION, else the default."""
    v = requested or os.environ.get("PCB_FREEROUTING_VERSION") or DEFAULT_VERSION
    if v not in VERSIONS:
        raise ValueError(f"Freerouting {v} is not an approved version {VERSIONS}")
    return v


def command(dsn: Path, ses: Path, job_timeout: int, fanout_timeout: bool = False) -> list[str]:
    """tools/freerouting arguments: one thread and the job timeout; the fanout stage gets the same limit only on
    request (2.4.1 and 2.5.0 both read `router.fanout.timeout`). Off by default, so the 2.4.1 reference keeps
    its e4 command. StickHub's 2.4.1 copper varies by a few segments between runs with or without it (same
    Freerouting score, T2 and vias; runs/referee/e5/fr_opt/), so exact copper is never a reproducibility test."""
    hms = _hms(job_timeout)
    cmd = [str(FREEROUTING), "-de", str(dsn), "-do", str(ses), "-mt", str(THREADS), f"--router.job_timeout={hms}"]
    return cmd + [f"--router.fanout.timeout={hms}"] if fanout_timeout else cmd


def _hms(s: float) -> str:
    s = max(1, int(s))
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"


def plan(budget_s: float, elapsed_s: float) -> tuple[float, int]:
    """(hard limit for the Freerouting process, its job_timeout) in seconds from now."""
    left = budget_s - elapsed_s - max(RESERVE_MIN_S, RESERVE_FRACTION * budget_s)
    return left, int(left - max(GRACE_MIN_S, GRACE_FRACTION * left))


def route(inp, out, budget_s: float, seed: int = 0, fr_version: str | None = None,
          fanout_timeout: bool = False) -> dict:
    t0 = time.monotonic()
    fr_version = version(fr_version)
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
    info: dict = {"baseline": f"freerouting-{fr_version}", "freerouting_version": fr_version, "threads": THREADS,
                  "seed": seed, "budget_s": budget_s}
    dsn, ses = work / "board.dsn", work / "board.ses"
    kicad_py.run("export-dsn", board, dsn)
    info["export_s"] = round(time.monotonic() - t0, 2)
    left, job_timeout = plan(budget_s, time.monotonic() - t0)
    info["freerouting_cap_s"], info["job_timeout_s"] = round(left, 1), job_timeout
    info["fanout_timeout_s"] = job_timeout if fanout_timeout else None
    if job_timeout >= 5:
        cmd = command(dsn, ses, job_timeout, fanout_timeout)
        env = {**os.environ, "PCB_FREEROUTING_VERSION": fr_version}
        env.pop("PCB_FREEROUTING", None)
        t1 = time.monotonic()
        with open(work / "freerouting.log", "w") as log:
            try:
                subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, timeout=left, cwd=work, env=env)
                info["freerouting_exit"] = "ok"
            except subprocess.TimeoutExpired:
                info["freerouting_exit"] = "killed"
        info["freerouting_s"] = round(time.monotonic() - t1, 2)
        text = (work / "freerouting.log").read_text(errors="replace")
        seen = sorted(set(_VERSION.findall(text)))
        info["freerouting_version_seen"] = seen[0] if len(seen) == 1 else (seen or None)
        if seen and seen != [fr_version]:
            raise RuntimeError(f"asked for Freerouting {fr_version}, its log says {seen}")
        scores = _SCORE.findall(text)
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
    ap.add_argument("--fr-version", choices=VERSIONS, default=None,
                    help=f"default: $PCB_FREEROUTING_VERSION, else {DEFAULT_VERSION}")
    ap.add_argument("--fanout-timeout", action="store_true",
                    help="also give Freerouting's fanout stage the job timeout (off by default, see command())")
    a = ap.parse_args()
    print(json.dumps(route(a.input, a.output, a.budget, a.seed, a.fr_version, a.fanout_timeout)))
