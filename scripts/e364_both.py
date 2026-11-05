"""E364 step 1: run k=1000 and k=8000 on the 2 boards at once (foreground, ~580 s)."""
import subprocess, os
os.makedirs('runs/builder/e364', exist_ok=True)
ps = [subprocess.Popen(['scripts/e364_run.sh', str(k)], stdout=open(f'runs/builder/e364/k{k}.log', 'w'), stderr=subprocess.STDOUT) for k in (1000, 8000)]
for p in ps:
    p.wait()
