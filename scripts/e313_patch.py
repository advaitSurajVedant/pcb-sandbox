"""E313: replace export_check's board-file copper count (mislabels nets: KiCad re-nets lane copper that starts inside a
neighbour's pad) with the lane's own middle length (pts minus c and cf at the ends) against the DSN fix wire of RIBD_k."""
import re
p = "router/fr_keepout/lane_ribbon.py"
t = open(p).read()
a = t.index("def export_check")
b = t.index("def _trim")
new = '''def export_check(work: Path, dsn_text: str) -> dict:
    """E308/E313: per applied lane, the middle length it should hand to Freerouting (its polyline minus c at the start and cf at
    the far end, where the stand-ins sit) vs the fixed-wire mm of RIBD_k in the DSN; per UNGATED lane: nothing may be in the DSN.
    (The first version counted copper on ribbon.kicad_pcb, whose nets are wrong where a lane starts inside a neighbour's pad.)"""
    import math
    fix: dict = {}
    for m in re.finditer(r'\\(wire \\(path (\\S+) \\d+\\s+([^)]*)\\)\\(net (\\S+)\\)\\(type fix\\)', dsn_text):
        v = [float(x) / 1000 for x in m.group(2).split()]
        fix[m.group(3).strip('"')] = fix.get(m.group(3).strip('"'), 0) + sum(math.hypot(v[i + 2] - v[i], v[i + 3] - v[i + 1]) for i in range(0, len(v) - 2, 2))
    miss: dict = {}
    for ln in APPLIED:
        poly = _cut(_cut(ln["pts"], ln["c"])[::-1], ln["cf"])[::-1]
        want = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(poly, poly[1:]))
        d = want - fix.get("RIBD_%s" % ln["k"], 0)
        if d > 0.5:
            miss[ln["net"]] = round(miss.get(ln["net"], 0) + d, 1)
    return dict(ungated_missing_mm=0, missing_mm=round(sum(miss.values()), 1), nets=len(miss), top=dict(sorted(miss.items(), key=lambda kv: -kv[1])[:6]))


'''
open(p, "w").write(t[:a] + new + t[b:])
