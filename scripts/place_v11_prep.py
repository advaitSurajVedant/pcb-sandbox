"""pcbnew helper (run with /usr/bin/python3): place_v11_prep.py <routed> <stripped_out> <json pairs [[net,ua,ub]..]>
Writes the board without tracks/vias to <stripped_out>; prints one JSON line: per pair the pad uuids (island BFS),
pad refs, pitch (mm, to the nearest pad of the same part) and gap (mm) to the nearest other-part pad."""
import json
import math
import sys

import pcbnew

src, dst, pairs = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
b = pcbnew.LoadBoard(src)
conn = b.GetConnectivity()
items = {}
for it in list(b.GetTracks()) + list(b.GetPads()):
    items[it.m_Uuid.AsString()] = it
allpads = list(b.GetPads())


def island_pads(it):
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
    return [v for v in seen.values() if isinstance(v, pcbnew.PAD)]


def pitch_of(p):
    best = 99.0
    for q in p.GetParentFootprint().Pads():
        if q.m_Uuid.AsString() == p.m_Uuid.AsString():
            continue
        d = math.hypot(p.GetPosition().x - q.GetPosition().x, p.GetPosition().y - q.GetPosition().y) / 1e6
        best = min(best, d)
    return best


def gap(p):
    best = 99.0
    ref = p.GetParentFootprint().GetReference()
    bb = p.GetBoundingBox()
    for q in allpads:
        if q.GetParentFootprint().GetReference() == ref:
            continue
        bq = q.GetBoundingBox()
        dx = max(bq.GetX() - bb.GetRight(), bb.GetX() - bq.GetRight(), 0)
        dy = max(bq.GetY() - bb.GetBottom(), bb.GetY() - bq.GetBottom(), 0)
        best = min(best, math.hypot(dx, dy) / 1e6)
    return best


out = []
for net, ua, ub in pairs:
    r = {"net": net}
    for key, u in (("a", ua), ("b", ub)):
        it = items.get(u)
        ps = island_pads(it) if it is not None else []
        r[key + "_pads"] = [p.m_Uuid.AsString() for p in ps]
        r[key + "_refs"] = sorted({p.GetParentFootprint().GetReference() + "." + p.GetNumber() for p in ps})[:4]
        if ps:
            r[key + "_pitch"] = round(min(pitch_of(p) for p in ps), 3)
            r[key + "_gap"] = round(min(gap(p) for p in ps), 3)
    out.append(r)
for t in list(b.GetTracks()):
    b.Remove(t)
pcbnew.SaveBoard(dst, b)
open(dst + ".json", "w").write(json.dumps(out))
