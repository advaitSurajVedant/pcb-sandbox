"""E359: arms SRT = SR + lay clock 1200 s; SW1T = SW1 (0.125 mm grid) + clock 1200 s. Out runs/builder/e359/lay.
python3 router/e359_lay.py --arms SRT,SW1T --boards a,b [--procs 12] [--cap 1500]"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from router import e346_run as e
from router import e338_lay_search as m
m.OUT = m.ROOT / "runs/builder/e359/lay"
m.ARMS["SRT"] = dict(m.ARMS["SR"], E359_LAYCAP="1200")
m.ARMS["SW1T"] = dict(m.ARMS["SR"], E350_MARG="0", E350_G="0.125", E359_LAYCAP="1200")
if __name__ == "__main__":
    if "--boards" not in sys.argv:
        sys.argv += ["--boards", ",".join(sorted({json.loads(l)["board"] for l in open(m.ROOT / "runs/builder/e343/rows.jsonl") if l.strip()}))]
    if "--cap" not in sys.argv:
        sys.argv += ["--cap", "1500"]
    m.main()
