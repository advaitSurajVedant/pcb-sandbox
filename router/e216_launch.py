import runpy, sys
from pathlib import Path
sys.argv[0] = str(Path(__file__).resolve().parents[1] / "scripts/e216_job.py")
runpy.run_path(sys.argv[0], run_name="__main__")
