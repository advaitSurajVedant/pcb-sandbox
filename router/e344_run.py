"""E344: lay alone with fan-out proposals (arm P of e340_replay_lay), on the 34 lay boards.
python3 router/e344_run.py --arms Prule,Pexitrule[,Pmribbon,Pmexit] [--boards a,b] [--procs 16]  (needs scripts/e344_props.py run first)
Arm P<x> reads runs/builder/e344/props/<x>/<board>.json (x = rule, exitrule, mribbon, mexit). S, F, R arms: router/e343_run.py.
Rows to runs/builder/e344/rows_lay.jsonl."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from router import e338_lay_search as m

m.OUT = m.ROOT / "runs/builder/e344/lay"
PROPS = m.ROOT / "runs/builder/e344/props"
BASE = {"E338_EXACT": "1", "E340_LOG": "1", "E343_PADFIX": "1", "E340_ARM": "P"}
for a in ("rule", "exitrule", "mribbon", "mexit", "designer", "search"):
    m.ARMS["P" + a] = dict(BASE)
_one = m.one


def one(job):
    n, arm, cap = job
    m.ARMS[arm] = dict(BASE, E344_PROPS=str(PROPS / arm[1:] / (n + ".json")))
    return _one(job)


m.one = one
if __name__ == "__main__":
    m.main()
