"""E182 run-both launcher: per board, Router v40 (arm e180off: board rules, no plan path) and the via-free plan (arm e181p) run side by side,
each with the board's whole e14 time (6 s per connection), Freerouting threads 1 each. Out runs/e143/e182-e180off/<board>/ and e182-e181p/<board>/;
then scripts/e182_read.py picks per board (shorts, rule errors, opens; ties keep v40) -> runs/e143/e182-pick/<board>/{routed.kicad_pcb,pick.json}.
usage: e182_launch.py [tag=e182] [boards comma list] [boards-in-parallel=4]   (pool = 2 x that, one slot per route)"""
import json, os, runpy, subprocess, sys
tag = sys.argv[1] if len(sys.argv) > 1 else "e182"
boards = (sys.argv[2] if len(sys.argv) > 2 else "kitspace_120-channel-test-board,kitspace_PSLab,74Logic_SA_ADC_SA-ADC,wavegen_waveform-generator").split(",")
par = int(sys.argv[3]) if len(sys.argv) > 3 else 4
os.environ["E161_OUT"] = tag
os.environ.setdefault("E161_RATE6", "1")
os.environ["E180_SF"] = "1"   # scorer's prepared input (E180) for the v40 arm
os.environ["E182_PLAN_RAW"] = "1"   # the plan arm keeps E181's raw copy + rules-in (designer file)
jobs = [[a, b] for b in boards for a in ("e180off", "e181p")]
p = os.path.join(os.environ.get("TMPDIR", "/tmp"), tag + "_jobs.json")
json.dump(jobs, open(p, "w"))
sys.argv = ["router/e143_launch.py", "--jobs", p, str(2 * par)]
try:
    runpy.run_path("router/e143_launch.py", run_name="__main__")
finally:
    subprocess.run(["uv", "run", "python", "scripts/e182_read.py", "--tag", tag, "--boards", ",".join(boards)])
