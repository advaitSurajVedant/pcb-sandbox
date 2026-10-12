"""pcb-2f59: run the part-B overlay for the named boards in sequence (foreground). Usage: corridor_b_run.py <board>..."""
import subprocess
import sys

for b in sys.argv[1:]:
    cp = subprocess.run(["uv", "run", "python", "scripts/corridor_overlay.py", "--board", b, "--part", "B"],
                        capture_output=True, text=True, timeout=1500)
    print((cp.stdout.strip().splitlines() or [""])[-1][:300] or ("FAIL " + b + " " + cp.stderr[-200:]))
