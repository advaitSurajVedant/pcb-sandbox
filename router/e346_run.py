"""E346: arm R of E343 (designer paths replayed, E343_PADFIX=1) with the per-net failure log, and arm P (same, plan = every bundle pin pair, direct branch replays the designer path).
python3 router/e346_run.py [--arms R|P] [--boards a,b] [--procs 16]. Work dirs and rows under runs/builder/e346/lay (work/<board>/<arm>)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from router import e343_run as r
from router import e338_lay_search as m

m.OUT = m.ROOT / "runs/builder/e346/lay"
m.ARMS["P"] = dict(m.ARMS["R"], E346_PLAN="1")
m.ARMS["P2"] = dict(m.ARMS["P"], E346_MULTIVIA="1")  # P + designer paths with 2+ vias laid piece by piece
for _a, _g in (("SP", "none"), ("CP", "designer"), ("LP", "line")):
    m.ARMS[_a] = dict(m.ARMS["P2"], E340_ARM="S", E347_GUIDE=_g, E348_LOG="1")
m.ARMS["SF"] = dict(m.ARMS["SP"], E350_FIX="1", E350_MARG="0.04")   # E350: search sees pads as the check does
m.ARMS["CF"] = dict(m.ARMS["SF"], E347_GUIDE="designer")   # E351: SF + designer path guide
m.ARMS["SNF"] = dict(m.ARMS["SF"], E349_PLAIN="1")   # E351: SF + plain layer rule
m.ARMS["SN"] =dict(m.ARMS["SP"], E349_PLAIN="1")   # E349: plain layer rule, our search
m.ARMS["RN"] = dict(m.ARMS["P2"], E349_PLAIN="1")   # E349: designer xy, plain layer rule
m.ARMS["SR"] = dict(m.ARMS["SF"], E352_RIBBON="1")   # E352: SF + one leader per bundle, wires as offsets
m.ARMS["RD"] = dict(m.ARMS["SR"], E353_ARM="D")   # E353: SR + bundles the designer changes layer on get one via row at the designer's row position
m.ARMS["RP"] = dict(m.ARMS["SR"], E353_ARM="P")   # E353: same, row at the plain-rule spot (middle of the first straight stretch)
if __name__ == "__main__":
    if "--arms" not in sys.argv:
        sys.argv += ["--arms", "R"]
    if "--boards" not in sys.argv:
        import json
        sys.argv += ["--boards", ",".join(sorted({json.loads(l)["board"] for l in open(m.ROOT / "runs/builder/e343/rows.jsonl") if l.strip()}))]
    m.main()
