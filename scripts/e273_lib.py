"""E273 d1: split spreading mm of neighbouring bus wires into (a) obstacle between, (b) unequal pitch, (c) near limit, (d) other. Informational."""
import json, math, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e266_split as S, e268_parts as P
ap, ROOT = S.ap, S.ROOT
import e256_lib


def samples(bundles, g, ob, open_nets, nid):
    owner = {}
    for i, bd in enumerate(bundles):
        for n in bd["nets"]:
            owner.setdefault(n, i)
    out = []
    for i, bd in enumerate(bundles):
        pp = min(bd["pitch_a"], bd["pitch_b"])
        ratio = max(bd["pitch_a"], bd["pitch_b"]) / max(pp, 1e-6)
        nets = bd["nets"]
        for n1, n2 in zip(nets, nets[1:]):
            if owner[n1] != i or owner[n2] != i or n1 in open_nets or n2 in open_nets:
                continue
            s2 = ob.get(n2) or []
            ok = {nid.get(n1, -9), nid.get(n2, -9), 0}
            for s in ob.get(n1) or []:
                L = math.hypot(s[2] - s[0], s[3] - s[1])
                if L < 1e-6:
                    continue
                ux, uy = (s[2] - s[0]) / L, (s[3] - s[1]) / L
                lim = max(0.6, 2.5 * (s[4] + 0.15), 1.2 * pp)
                n = max(1, int(L / 0.25)); w = L / n
                for k in range(n):
                    px, py = s[0] + ux * (k + .5) * w, s[1] + uy * (k + .5) * w
                    best = None
                    for o in s2:
                        if o[5] != s[5]:
                            continue
                        Lo = math.hypot(o[2] - o[0], o[3] - o[1])
                        if Lo < 1e-6 or abs(ux * (o[2] - o[0]) / Lo + uy * (o[3] - o[1]) / Lo) < 0.94:
                            continue
                        dx, dy = o[2] - o[0], o[3] - o[1]
                        t = max(0, min(1, ((px - o[0]) * dx + (py - o[1]) * dy) / (dx * dx + dy * dy)))
                        q = (o[0] + t * dx, o[1] + t * dy)
                        d = math.hypot(px - q[0], py - q[1])
                        if best is None or d < best[0]:
                            best = (d, q)
                    if best is None:
                        continue
                    d, q = best
                    if d <= lim:
                        out.append(dict(kind="kept", w=w, pt=(px, py), q=q, ok=ok, layer=s[5], pp=pp))
                        continue
                    m = max(2, int(d / 0.2)); obst = False
                    for j in range(1, m):
                        x = q[0] + (px - q[0]) * j / m; y = q[1] + (py - q[1]) * j / m
                        if not S.clear_at(g, x, y, s[5], ok, 0.05):
                            obst = True; break
                    c = "a" if obst else "b" if ratio >= 1.5 else "c" if d < 2 * lim else "d"
                    out.append(dict(kind="spread", w=w, cls=c))
    return out


