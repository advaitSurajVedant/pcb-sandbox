"""Run one Referee check script under runs/referee/ as a tools/gpu-run job (tools/gpu-run takes only scripts under
router/ or eval/). Not part of the scored evaluator: it only starts the named script, unchanged, with the same
interpreter, its arguments and the repository root as working directory, and returns its exit code.

  tools/gpu-run <name> uv run python eval/jobs/run_script.py runs/referee/<task>/<script>.py [args ...]
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main(argv: list[str]) -> int:
    if not argv:
        print("usage: run_script.py runs/referee/<task>/<script>.py [args ...]", file=sys.stderr)
        return 64
    script = (ROOT / argv[0]).resolve()
    allowed = (ROOT / "runs" / "referee").resolve()
    if allowed not in script.parents or script.suffix != ".py" or not script.is_file():
        print(f"script must be a .py file under runs/referee/: {argv[0]}", file=sys.stderr)
        return 64
    return subprocess.call([sys.executable, str(script), *argv[1:]], cwd=ROOT)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
