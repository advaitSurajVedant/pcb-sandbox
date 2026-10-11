"""pcb-x0cy: which call gives an item's island on this pcbnew (9.0.8)? usage: pcbnew_probe.py"""
import json
from pathlib import Path

import pcbnew

D = Path(__file__).resolve().parents[1] / "runs/builder/route-repeat/dbg"
c = json.loads((D / "conn.json").read_text())
b = pcbnew.LoadBoard(str(D / "pre.kicad_pcb"))
items = {it.m_Uuid.AsString(): it for it in list(b.GetTracks()) + list(b.GetPads())}
A, B = items[c["ua"]], items[c["ub"]]
conn = b.GetConnectivity()
for name, fn in [
    ("intVector", lambda it: conn.GetConnectedItems(it, pcbnew.intVector([pcbnew.PCB_TRACE_T, pcbnew.PCB_VIA_T, pcbnew.PCB_PAD_T]))),
    ("tracks", lambda it: conn.GetConnectedTracks(it)),
    ("pads", lambda it: conn.GetConnectedPads(it)),
    ("padsvias", lambda it: conn.GetConnectedPadsAndVias(it)),
]:
    for lab, it in (("A", A), ("B", B)):
        try:
            r = list(fn(it))
            print(name, lab, type(it).__name__, len(r), [type(x).__name__ for x in r][:6])
        except Exception as e:
            print(name, lab, "RAISES", type(e).__name__, str(e)[:120])
