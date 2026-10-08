"""Detached entry for scoreboard/tools/score_release.py (tools/gpu-run only starts scripts under eval/ or router/).

  tools/gpu-run <name> uv run python eval/jobs/score_release.py --spec ... --suite ... --candidate-version N ...
takes exactly the arguments of scoreboard/tools/score_release.py and replaces this process with it (same argv,
stdout, exit code). Like gpu-run's own rule for eval/ and router/, it refuses (exit 65) when scoreboard/tools/
differs from the base commit (PCB_BASE_COMMIT, else HEAD) or has untracked files, so a detached scoring job runs
committed code only. --help/-h skips that check.
"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TARGET = ROOT / "scoreboard" / "tools" / "score_release.py"


def tools_committed(base: str) -> bool:
    git = ["git", "-C", str(ROOT)]
    diff = subprocess.run(git + ["diff", "--quiet", base, "--", "scoreboard/tools"], capture_output=True)
    untracked = subprocess.run(git + ["ls-files", "--others", "--exclude-standard", "--", "scoreboard/tools"],
                               capture_output=True, text=True)
    return diff.returncode == 0 and untracked.returncode == 0 and not untracked.stdout.strip()


def main() -> None:
    args = sys.argv[1:]
    if not {"-h", "--help"} & set(args):
        base = os.environ.get("PCB_BASE_COMMIT") or "HEAD"
        if not tools_committed(base):
            print(f"score_release job: scoreboard/tools/ differs from {base} or has untracked files; commit first",
                  file=sys.stderr)
            sys.exit(65)
    sys.stdout.flush()
    os.execv(sys.executable, [sys.executable, str(TARGET), *args])


if __name__ == "__main__":
    main()
