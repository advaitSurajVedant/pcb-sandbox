"""E190 full-route launcher: Router v40 (arm e180off: board rules, scorer's prepared input, 6 s per connection) with PCB_E190=1
(power pour ends min(600 s, 6% of the budget) early; the last pass then gets that time). Boards Aleste, P8000, ExG Shield, 74Logic, wavegen.
Out runs/e143/e190-full-e180off/<board id>/ (e143_launch adds the arm to the tag). Then scripts/e190_read.py.
usage: e190_launch.py [pool=5]"""
import json, os, runpy, subprocess, sys
BOARDS = ["Aleste-520EX_aleste", "P8000_WDC_Emulator_P8000_WDC_Emulator", "OpenHardwareExG_Shield_OpenHardwareExG_Shield",
          "74Logic_SA_ADC_SA-ADC", "wavegen_waveform-generator"]
pool = int(sys.argv[1]) if len(sys.argv) > 1 else 5
if len(sys.argv) > 2:
    BOARDS = sys.argv[2].split(",")   # smoke: a subset
os.environ["PCB_E190"] = "1"
os.environ["E161_OUT"] = "e190-full"
os.environ.setdefault("E161_RATE6", "1")
os.environ["E180_SF"] = "1"
p = os.path.join(os.environ.get("TMPDIR", "/tmp"), "e190_jobs.json")
json.dump([["e180off", b] for b in BOARDS], open(p, "w"))
sys.argv = ["router/e143_launch.py", "--jobs", p, str(pool)]   # e143_launch sorts longest budget first
try:
    runpy.run_path("router/e143_launch.py", run_name="__main__")
finally:
    subprocess.run(["uv", "run", "python", "scripts/e190_read.py"])
