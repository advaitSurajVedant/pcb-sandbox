"""pcb-c6x step 2 driver (for tools/gpu-run): routes todo.txt boards, 4 at once on CPUs 8-15,24-31.
usage: c6x_drive.py [budget_s=300]"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
budget = sys.argv[1] if len(sys.argv) > 1 else "300"
boards = (ROOT / "runs/builder/c6x/todo.txt").read_text().split()


def go(b):
    subprocess.run(["taskset", "-c", "8-15,24-31", sys.executable, "scripts/c6x_route.py", b, budget], cwd=ROOT,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


with ThreadPoolExecutor(6) as ex:
    list(ex.map(go, boards))
