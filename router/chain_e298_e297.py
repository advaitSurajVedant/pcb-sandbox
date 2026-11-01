"""Chain: E298 srambo route with per-lane rollback, then the E297 noise jobs (model, wl, best layouts)."""
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
env = dict(os.environ, E295_CAP="1", E295_TIGHT="1", E298_ROLLBACK="1", PCB_STAGES="1")
r = subprocess.call(["uv", "run", "python", "router/e295_launch.py", "srambo"], cwd=ROOT, env=env)
print("part 1 e298 srambo exit", r, flush=True)
r = subprocess.call(["uv", "run", "python", "router/e297_noise_launch.py"], cwd=ROOT)
print("part 2 e297 noise exit", r, flush=True)
