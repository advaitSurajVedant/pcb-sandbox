"""Run one of the placement scripts with PLACE_OUT=runs/builder/placement-v3 (sandbox rejects env prefixes).
usage: python3 scripts/pv3_run.py place_run_all.py|eval_p0_all.py|pad_check_all.py [args...]
pad_check_all.py takes its dir as argv[1]; it is passed runs/builder/placement-v3 here."""
import os
import runpy
import sys

OUT = "runs/builder/placement-v3"
os.environ["PLACE_OUT"] = OUT
os.environ["PLACE_CHANNEL"] = "1"  # placement-v3 channels (placer default 0 = v2 until registered)
name = sys.argv[1]
sys.argv = [name] + ([OUT] if name == "pad_check_all.py" else []) + sys.argv[2:]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), name), run_name="__main__")
