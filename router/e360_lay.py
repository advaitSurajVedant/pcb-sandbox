"""E360: arms SW1T (E359 fine grid, clock 1200 s) and RES (same + E360_RESERVE=1). Out runs/builder/e360/lay (E360_OUT overrides).
python3 router/e360_lay.py --arms SW1T,RES --boards a,b [--procs 12] [--cap 1500]"""
import sys, json, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from router import e346_run as e
from router import e338_lay_search as m
m.OUT = m.ROOT / os.environ.get("E360_OUT", "runs/builder/e360/lay")
m.ARMS["SW1T"] = dict(m.ARMS["SR"], E350_MARG="0", E350_G="0.125", E359_LAYCAP=os.environ.get("E360_LAYCAP", "1200"))
m.ARMS["RES"] = dict(m.ARMS["SW1T"], E360_RESERVE="1")
m.ARMS["RESF"] = dict(m.ARMS["SW1T"], E360_RESERVE="1", E360_FIX="1")
m.ARMS["PICK"] = dict(m.ARMS["SW1T"], E368_PICK="1")
if __name__ == "__main__":
    if "--boards" not in sys.argv:
        sys.argv += ["--boards", ",".join(sorted({json.loads(l)["board"] for l in open(m.ROOT / "runs/builder/e343/rows.jsonl") if l.strip()}))]
    if "--cap" not in sys.argv:
        sys.argv += ["--cap", "1500"]
    m.main()
