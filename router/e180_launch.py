"""E180 4-arm job: {120-channel, PSLab} x (e180off v40 plain, e180m model top 10, e180p plain guess top 10, e180m30 model top 30), all with the
board rules (PCB_WITH_RULES=1, no plan path), e14 time. Out runs/e143/e180-<arm>/<board>/. Start: tools/gpu-run e180 uv run python router/e180_launch.py"""
import json, os, runpy, sys
os.environ["E161_OUT"] = "e180"
os.environ.setdefault("E161_RATE6", "1")
os.environ["E180_SF"] = "1"   # inputs from runs/structure-freeze/dev-v2-rs2 (E177's raw pcbench copy had 2 pads parsed on 120-channel: 1 pick)
boards = ["kitspace_PSLab", "kitspace_120-channel-test-board"]
jobs = [[a, b] for b in boards for a in ("e180off", "e180m", "e180p", "e180m30")]
p = os.path.join(os.environ.get("TMPDIR", "/tmp"), "e180_jobs.json")
json.dump(jobs, open(p, "w"))
sys.argv = ["router/e143_launch.py", "--jobs", p, "4"]
runpy.run_path("router/e143_launch.py", run_name="__main__")
