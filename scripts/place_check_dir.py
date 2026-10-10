"""usage: place_check_dir.py DIR -- rule 5 on a placed folder: eval_p0_all (P0), pad_check_all, placement_compare.
Prints 3 summary lines (script, exit code, last stdout line, last stderr line)."""
import os
import subprocess
import sys

d = sys.argv[1]
env = dict(os.environ, PLACE_OUT=d)
for cmd, e in ((["scripts/eval_p0_all.py"], env), (["scripts/pad_check_all.py", d], os.environ),
               (["scripts/placement_compare.py", d, d + "/compare_v4.tsv"], os.environ)):
    p = subprocess.run(["uv", "run", "python"] + cmd, capture_output=True, text=True, env=e)
    print(cmd[0].split("/")[-1], p.returncode, (p.stdout.strip().splitlines() or [""])[-1][:300],
          (p.stderr.strip().splitlines() or [""])[-1][:150])
