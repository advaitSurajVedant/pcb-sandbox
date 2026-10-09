"""Per-board CPU-time wrapper for A/A noise runs (pcb-2mc). Not part of the scored evaluator.

usage (inside a candidate spec command): python3 runs/aa-tools/cpu_wrap.py <router command ...>
The output path is the argument that follows the input board in the router command; this wrapper finds it as the
first argument ending in "routed.kicad_pcb" (eval/run_suite.py names every output that way).
It runs the router command unchanged (same argv, stdout/stderr passed through, same exit code) and writes cpu.json
next to the output: affinity, load averages, wall and CPU time of the whole router process tree. When run_suite
kills the board at its time cap, cpu.json keeps "status": "started": that row is censored, never scored.
"""
from __future__ import annotations

import json
import os
import resource
import subprocess
import sys
import time
from pathlib import Path


def cpu_list(cpus) -> str:
    out, run = [], []
    for c in sorted(cpus):
        if run and c == run[-1] + 1:
            run.append(c)
            continue
        if run:
            out.append(f"{run[0]}-{run[-1]}" if len(run) > 1 else str(run[0]))
        run = [c]
    if run:
        out.append(f"{run[0]}-{run[-1]}" if len(run) > 1 else str(run[0]))
    return ",".join(out)


def side_path(cmd: list[str]) -> Path | None:
    outs = [a for a in cmd if a.endswith("routed.kicad_pcb")]
    return Path(outs[0]).parent / "cpu.json" if outs else None


def main(cmd: list[str]) -> int:
    if not cmd:
        print("usage: cpu_wrap.py <command ...>", file=sys.stderr)
        return 64
    side = side_path(cmd)
    info = {"cmd": cmd, "affinity": cpu_list(os.sched_getaffinity(0)),
            "load_start": [round(x, 2) for x in os.getloadavg()],
            "started": time.strftime("%Y-%m-%dT%H:%M:%S"), "status": "started"}
    if side:
        side.write_text(json.dumps(info))
    t0 = time.monotonic()
    rc = subprocess.run(cmd).returncode
    ru = resource.getrusage(resource.RUSAGE_CHILDREN)
    info.update({"status": "done", "rc": rc, "wall_s": round(time.monotonic() - t0, 3),
                 "cpu_user_s": round(ru.ru_utime, 3), "cpu_sys_s": round(ru.ru_stime, 3),
                 "cpu_s": round(ru.ru_utime + ru.ru_stime, 3), "max_rss_kb": ru.ru_maxrss,
                 "load_end": [round(x, 2) for x in os.getloadavg()],
                 "finished": time.strftime("%Y-%m-%dT%H:%M:%S")})
    if side:
        side.write_text(json.dumps(info))
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
