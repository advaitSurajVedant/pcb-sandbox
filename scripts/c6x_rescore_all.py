"""runs c6x_rescore.py in 4 shards pinned to CPUs 8-15,24-31; usage: c6x_rescore_all.py"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def go(s):
    subprocess.run(["taskset", "-c", "8-15,24-31", sys.executable, "scripts/c6x_rescore.py", str(s), "4"], cwd=ROOT)


with ThreadPoolExecutor(4) as ex:
    list(ex.map(go, range(4)))
