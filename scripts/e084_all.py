"""E084 step 2 (b): rows for the given runs (default r3). usage: e084_all.py r3 [r1 r2]; rows append."""
import subprocess
import sys

boards = ["kitspace_PSLab", "kitspace_120-channel-test-board", "karabas-nano_karabas-nano-revB", "Aleste-520EX_aleste"]
for run in sys.argv[1:] or ["r3"]:
    for b in boards:
        for site in ("learned",):   # plain rows are kept from the first pass
            subprocess.run(["uv", "run", "python", "scripts/e084_run.py", b, run, site, "500"], timeout=1500)
            print("done", b, run, site, flush=True)
