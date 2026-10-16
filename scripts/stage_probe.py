"""pcbnew helper (/usr/bin/python3): stage_probe.py <board> <json [[net,[refsA],[refsB]]..]> -> one JSON line:
per pair: conn (an A island holds a B pad), stubA, stubB (track mm in the island of the first A / B pad)."""
import json
import sys

import pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
pairs = json.loads(sys.argv[2])
conn = b.GetConnectivity()
pads = {p.GetParentFootprint().GetReference() + "." + p.GetNumber(): p for p in b.GetPads()}


def island(it):
    seen = {it.m_Uuid.AsString(): it}
    q = [it]
    while q:
        x = q.pop()
        try:
            nb = list(conn.GetConnectedTracks(x)) + list(conn.GetConnectedPads(x))
        except Exception:
            nb = []
        for y in nb:
            k = y.m_Uuid.AsString()
            if k not in seen:
                seen[k] = y
                q.append(y)
    return list(seen.values())


def info(refs):
    p = next((pads[r] for r in refs if r in pads), None)
    if p is None:
        return None, set(), 0.0
    its = island(p)
    names = {i.GetParentFootprint().GetReference() + "." + i.GetNumber() for i in its if isinstance(i, pcbnew.PAD)}
    ln = sum(i.GetLength() for i in its if isinstance(i, pcbnew.PCB_TRACK) and not isinstance(i, pcbnew.PCB_VIA)) / 1e6
    return p, names, round(ln, 2)


out = []
for net, ra, rb in pairs:
    pa, na, la = info(ra)
    pb, nb_, lb = info(rb)
    out.append({"conn": bool(na & set(rb)) if pa is not None else None, "stubA": la, "stubB": lb})
print(json.dumps(out))
