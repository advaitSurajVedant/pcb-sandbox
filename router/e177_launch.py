"""E177 3-arm job: PSLab and 120-channel x (off = v40 plain, e177m = model top 30, e177p = plain-guess top 30), each at the e14 board time
(6 s per connection, 600..14400 s), one pool of 6. Out runs/e143/e177-<arm>/<board>/. Start: tools/gpu-run e177 uv run python router/e177_launch.py
(only when E176's job has finished: tools/gpu-run --status)."""
import json, os, runpy, sys, tempfile
os.environ["E161_OUT"] = "e177"
os.environ["E177_A"] = "1"           # arm 'off' also gets the e14 time, so the three arms differ only in the layer-change step
os.environ.setdefault("E161_RATE6", "1")
boards = ["kitspace_PSLab", "kitspace_120-channel-test-board"]
jobs = [[a, b] for b in boards for a in ("off", "e177m", "e177p")]
p = os.path.join(os.environ.get("TMPDIR", "/tmp"), "e177_jobs.json")
json.dump(jobs, open(p, "w"))
sys.argv = ["router/e143_launch.py", "--jobs", p, "6"]
runpy.run_path("router/e143_launch.py", run_name="__main__")
