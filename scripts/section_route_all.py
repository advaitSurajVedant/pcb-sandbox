"""Run section_route3.py for the 4 boards in parallel (foreground, waits), then write the table."""
import subprocess, sys
boards = ["Nunchuk", "Aleste", "karabas-nano", "PSLab"]
ps = [subprocess.Popen(["/usr/bin/python3", "scripts/section_route3.py", "run", b],
                       stdout=open(f"runs/builder/e385/s4_{b}.log", "w"), stderr=subprocess.STDOUT) for b in boards]
for p in ps:
    p.wait()
subprocess.run(["/usr/bin/python3", "scripts/section_route3.py", "table"])
