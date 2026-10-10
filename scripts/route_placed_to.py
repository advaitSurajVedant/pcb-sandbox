"""usage: uv run python scripts/route_placed_to.py OUTDIR [route_placed.py args...]
Sets ROUTE_OUT=OUTDIR (route_placed.py's output folder) and runs router/place/route_placed.py in this process."""
import os
import runpy
import sys

os.environ["ROUTE_OUT"] = sys.argv[1]
sys.argv = ["router/place/route_placed.py"] + sys.argv[2:]
runpy.run_path("router/place/route_placed.py", run_name="__main__")
