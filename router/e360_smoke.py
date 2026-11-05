"""E360 smoke: lay only, both arms, srambo_1 and decelerator403, into runs/builder/e360/smoke.
E360_SMOKE_CAP (s, default 450) is the lay clock; the full 1200 s clock is for the job (e360_job.py).
Run: python3 router/e360_smoke.py"""
import os, sys, runpy
from pathlib import Path
os.environ["E360_OUT"] = "runs/builder/e360/smoke"
os.environ["E360_LAYCAP"] = os.environ.get("E360_SMOKE_CAP", "150")
R = Path(__file__).resolve().parents[1]
sys.argv = [str(R / "router/e360_lay.py"), "--arms", os.environ.get("E360_SMOKE_ARMS", "SW1T,RES"), "--procs", "4", "--cap", os.environ.get("E360_SMOKE_PROCCAP", "590"),
            "--boards", os.environ.get("E360_SMOKE_BOARDS", "decelerator4030_decelerator4030,srambo_1_srambo_1")]
runpy.run_path(str(R / "router/e360_lay.py"), run_name="__main__")
