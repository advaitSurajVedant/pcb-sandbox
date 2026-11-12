import subprocess, sys
S = ("v63 plus pad-spacing rings (PCB_E513=1): on boards whose own pad clearance exceeds the DSN default by over 0.3 mm, "
     "the DSN gets per-pad clearance rings so Freerouting keeps its wires; no margin; other boards unchanged. "
     "The E513 job also ran narrow necks in both arms (v67 setting); v69 does not.")
cmd = ["python3", "tools/lab.py", "version", "add", "fr-keepout-v69", "--parent", "fr-keepout-v63", "--like", "fr-keepout-v63", "--exp", "E513",
       "--set", "rules.PCB_E513=1", "--set", "rules.pad_rings=only_where_ring_check_fires_no_margin", "--summary", S]
r = subprocess.run(cmd, capture_output=True, text=True)
print(r.returncode, (r.stdout + r.stderr)[-600:])
