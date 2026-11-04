"""E356 step 1: arm SR plus the designer-path fit log (E356_LOG) for failed search legs. Output runs/builder/e356/lay.
python3 router/e356_run.py [--boards a,b] [--procs 16] [--cap 1500]"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from router import e346_run as e
from router import e338_lay_search as m
m.OUT = m.ROOT / "runs/builder/e356/lay"
m.ARMS["SR6"] = dict(m.ARMS["SR"], E356_LOG="1")
if __name__ == "__main__":
    if "--arms" not in sys.argv:
        sys.argv += ["--arms", "SR6"]
    if "--boards" not in sys.argv:
        sys.argv += ["--boards", ",".join(sorted({json.loads(l)["board"] for l in open(m.ROOT / "runs/builder/e343/rows.jsonl") if l.strip()}))]
    if "--cap" not in sys.argv:
        sys.argv += ["--cap", "1500"]
    m.main()
