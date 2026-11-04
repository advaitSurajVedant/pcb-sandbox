"""E356 step 2: arm SW0 = SR with search margin 0; SW1 = SW0 on a 0.125 mm grid. Output runs/builder/e356/sw.
python3 router/e356_sw.py --arms SW0 --boards a,b [--procs 16]"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from router import e346_run as e
from router import e338_lay_search as m
m.OUT = m.ROOT / "runs/builder/e356/sw"
m.ARMS["SW0"] = dict(m.ARMS["SR"], E350_MARG="0")
m.ARMS["SW1"] = dict(m.ARMS["SW0"], E350_G="0.125")
if __name__ == "__main__":
    if "--boards" not in sys.argv:
        sys.argv += ["--boards", ",".join(sorted({json.loads(l)["board"] for l in open(m.ROOT / "runs/builder/e343/rows.jsonl") if l.strip()}))]
    if "--cap" not in sys.argv:
        sys.argv += ["--cap", "1500"]
    m.main()
