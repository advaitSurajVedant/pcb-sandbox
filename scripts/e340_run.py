"""E340: lay alone, arms S/R/F on the E338 boards. python3 scripts/e340_run.py --arms S,R,F [--boards a,b] [--procs 16] [--cap 300]
Rows to runs/builder/e340/rows.jsonl (reuses e338_lay_search.one)."""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from router import e338_lay_search as m

m.OUT = m.ROOT / "runs/builder/e340"
m.ARMS.update({"S": {"E338_EXACT": "1", "E340_LOG": "1"}, "R": {"E338_EXACT": "1", "E340_ARM": "R"}, "F": {"E338_EXACT": "1", "E340_ARM": "F"}})

_one = m.one


def one(job):
    row = _one(job)
    try:
        lj = json.loads((m.OUT / "work" / job[0] / job[1] / "lay.json").read_text().strip().splitlines()[-1])
        row["e340"] = lj.get("e340")
        row["unlaid"] = row.get("unlaid")
    except Exception:
        pass
    return row


m.one = one
if __name__ == "__main__":
    m.main()
