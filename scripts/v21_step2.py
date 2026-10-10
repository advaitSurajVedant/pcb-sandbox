"""pcb-3yu step 2 driver: route boards once each with the tree's router (informational).

usage: uv run python scripts/v21_step2.py <board folder name> ...   (at most 4 at a time; resumable)
Output: runs/builder/v21-step2/<board>/{input.kicad_pcb,routed.kicad_pcb,candidate.log,run.json,keep/}
Command = the evaluator's (eval/run_suite.py:103), pinned to cores 8-15,24-31, killed at 300 s.
"""
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "runs/eval/fr-keepout@v20-e5/dev-v2"
OUT = ROOT / "runs/builder/v21-step2"
LIMIT_S = 300


def one(name: str) -> dict:
    d = OUT / name
    if (d / "routed.kicad_pcb").exists() and (d / "candidate.log").exists():
        return {"board": name, "skipped": True}
    d.mkdir(parents=True, exist_ok=True)
    for f in ("input.kicad_pcb", "input.kicad_pro"):
        shutil.copyfile(SRC / name / "s0" / f, d / f)
    env = dict(os.environ, FR_KEEPOUT_KEEP=str((d / "keep").relative_to(ROOT)))
    cmd = ["taskset", "-c", "8-15,24-31", "uv", "run", "python", "-m", "router.fr_keepout",
           str((d / "input.kicad_pcb").relative_to(ROOT)), str((d / "routed.kicad_pcb").relative_to(ROOT)),
           str(LIMIT_S), "0"]
    t0 = time.monotonic()
    status = "ok"
    try:
        p = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True, timeout=LIMIT_S)
        (d / "candidate.log").write_text(p.stdout)
        (d / "stderr.log").write_text(p.stderr[-4000:])
        if p.returncode:
            status = f"exit{p.returncode}"
    except subprocess.TimeoutExpired as e:
        status = "timeout"
        (d / "candidate.log").write_text((e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or ""))
    rec = {"board": name, "status": status, "wall_s": round(time.monotonic() - t0, 1)}
    (d / "run.json").write_text(json.dumps(rec))
    return rec


def main():
    names = sys.argv[1:]
    with ThreadPoolExecutor(max_workers=4) as ex:
        for rec in ex.map(one, names):
            print(json.dumps(rec))


if __name__ == "__main__":
    main()
