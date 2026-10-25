"""E085: run the path arm on the unclean boards of one stored run, 4 at a time.
usage: uv run python scripts/e085_all.py [run=r3]"""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

run = sys.argv[1] if len(sys.argv) > 1 else "r3"
rid = "fr-keepout@v34-e9-" + run
d = "runs/autopsy/fr-keepout@v34-e9-r3/dev-v2-rs"
boards = sorted(f[:-5] for f in os.listdir(d) if f.endswith(".json") and f != "summary.json")
os.makedirs("runs/builder/e085", exist_ok=True)


def one(b):
    with open("runs/builder/e085/log-%s-%s.txt" % (b, run), "w") as fh:
        subprocess.run([sys.executable, "scripts/e085_run.py", b, "path", run, "120"], stdout=fh, stderr=subprocess.STDOUT)


with ThreadPoolExecutor(4) as ex:
    list(ex.map(one, boards))
print(len(boards), "boards done")
