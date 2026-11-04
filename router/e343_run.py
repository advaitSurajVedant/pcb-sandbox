"""E343: lay alone, arms S/R/F with E343_PADFIX=1 and S0/R0/F0 (cause tags, no fix) on the E338 boards.
python3 scripts/e343_run.py --arms S0,R0,S,R,F [--boards a,b] [--procs 16] [--cap 300]. Rows to runs/builder/e343/rows.jsonl."""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from router import e338_lay_search as m

m.OUT = m.ROOT / "runs/builder/e343"
base = {"E338_EXACT": "1", "E340_LOG": "1"}
for a, extra in (("S", {}), ("R", {"E340_ARM": "R"}), ("F", {"E340_ARM": "F"})):
    m.ARMS[a + "0"] = dict(base, **extra)
    m.ARMS[a] = dict(base, E343_PADFIX="1", **extra)
_one = m.one


def one(job):
    row = _one(job)
    try:
        lj = json.loads((m.OUT / "work" / job[0] / job[1] / "lay.json").read_text().strip().splitlines()[-1])
        row["e340"] = lj.get("e340")
    except Exception:
        pass
    return row


m.one = one
if __name__ == "__main__":
    m.main()
