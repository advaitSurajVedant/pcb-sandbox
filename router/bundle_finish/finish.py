"""E066: close the open connections of a routed board by laying them on a fine grid, shifting whole bundles aside when
a bundle is in the way. Keep a step only if DRC shows no new violation of any kind. Run with /usr/bin/python3.

    finish(src, dst, budget_s, log) -> dict(before_unconn, after_unconn, tried, kept, ...)
"""
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

import pcbnew

from .blocked import Model
from .lay import lay
from .shift import shift_bundle

_B = re.compile(r"\[([^\]]*)\]")
SCALE, CMIN = 0.35, 0.04
EXT = (".kicad_pro", ".kicad_dru")


def _sidecars(src, dst):
    for ext in EXT:
        if Path(src).with_suffix(ext).exists() and Path(src).with_suffix(ext).resolve() != Path(dst).with_suffix(ext).resolve():
            shutil.copyfile(Path(src).with_suffix(ext), Path(dst).with_suffix(ext))


def refill(path):
    """E101: refill every zone in place, as the scorer does before its DRC (the stored fill is stale after new copper)."""
    if not os.environ.get("BUNDLE_REFILL"):
        return
    b = pcbnew.LoadBoard(str(path))
    zs = [z for z in b.Zones() if not z.GetIsRuleArea()]
    if zs:
        pcbnew.ZONE_FILLER(b).Fill(zs)
        pcbnew.SaveBoard(str(path), b)


def drc(path):
    with tempfile.TemporaryDirectory() as td:
        w = Path(td) / "b.kicad_pcb"
        shutil.copyfile(path, w)
        _sidecars(path, w)
        subprocess.run(["tools/kicad-cli", "pcb", "drc", "--format", "json", "--severity-all", "--units", "mm", "-o",
                        str(Path(td) / "r.json"), str(w)], capture_output=True, timeout=900)
        return json.load(open(Path(td) / "r.json"))


def counts(r):
    d = {}
    for v in r.get("violations") or []:
        d[v["type"]] = d.get(v["type"], 0) + 1
    return d, len(r.get("unconnected_items") or [])


def vkeys(r):
    """Multiset of violations as (rule, sorted object types): the first word of each item description."""
    d = {}
    for v in r.get("violations") or []:
        k = (v["type"], tuple(sorted((i.get("description") or "?").split(" ")[0] for i in v.get("items") or [])))
        d[k] = d.get(k, 0) + 1
    return d


def vdelta(new, old):
    return {"%s|%s" % (k[0], "+".join(k[1])): n - old.get(k, 0) for k, n in new.items() if n > old.get(k, 0)}


def opens(r):
    c = []
    for v in r.get("unconnected_items") or []:
        its = v.get("items") or []
        if len(its) == 2:
            n = [m.group(1) for m in (_B.search(i.get("description") or "") for i in its) if m]
            if n:
                c.append((n[0], its[0], its[1]))
    return c


def _resolve(b, it, other):
    u = it["uuid"]
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            if pd.m_Uuid.AsString() == u:
                p = pd.GetPosition()
                return p.x / 1e6, p.y / 1e6, (0 if pd.IsOnLayer(pcbnew.F_Cu) else 1)
    for t in b.GetTracks():
        if t.m_Uuid.AsString() == u:
            ly = 0 if t.GetLayer() == pcbnew.F_Cu else 1
            if t.GetClass() == "PCB_VIA":
                p = t.GetPosition()
                return p.x / 1e6, p.y / 1e6, ly
            e = [(t.GetStart().x / 1e6, t.GetStart().y / 1e6), (t.GetEnd().x / 1e6, t.GetEnd().y / 1e6)]
            e.sort(key=lambda q: (q[0] - other[0]) ** 2 + (q[1] - other[1]) ** 2)
            return e[0][0], e[0][1], ly
    return None


def _ends(b, ia, ib):
    pa, pb = (ia["pos"]["x"], ia["pos"]["y"]), (ib["pos"]["x"], ib["pos"]["y"])
    return _resolve(b, ia, pb), _resolve(b, ib, pa)


def _one_wire(b, members, path):
    """E124 control arm (BUNDLE_ONE_WIRE=1): of the blocking bundle wires keep the one the path runs closest to."""
    import math
    if os.environ.get("BUNDLE_ONE_WIRE") != "1" or len(members) < 2 or not path:
        return members
    trk = {t.m_Uuid.AsString(): t for t in b.GetTracks() if t.GetClass() == "PCB_TRACK"}

    def dist(t):
        a, e = t.GetStart(), t.GetEnd()
        dx, dy = e.x - a.x, e.y - a.y
        L2 = dx * dx + dy * dy or 1
        best = 1e30
        for c in path:
            px, py = c[0] * 1e6, c[1] * 1e6
            u = max(0.0, min(1.0, ((px - a.x) * dx + (py - a.y) * dy) / L2))
            best = min(best, math.hypot(px - a.x - u * dx, py - a.y - u * dy))
        return best
    cand = [u for u in members if u in trk]
    return [min(cand, key=lambda u: dist(trk[u]))] if cand else members


def finish(src, dst, budget_s, log, tries=((0.25, 1), (0.25, -1), (0.5, 1), (0.5, -1)), window=False):
    t0 = time.monotonic()
    work = Path(dst)
    q = pcbnew.LoadBoard(str(src))
    q.BuildConnectivity()
    if q.GetConnectivity().GetUnconnectedCount(True) == 0:   # nothing open: leave the board alone
        if Path(src).resolve() != work.resolve():
            shutil.copyfile(src, work)
        return dict(before_unconn=0, after_unconn=0, tried=0, kept=0, drc_before={}, drc_after={}, seconds=round(time.monotonic() - t0, 2), noop=True)
    shutil.copyfile(src, work)
    _sidecars(src, work)
    refill(work)
    base = drc(work)
    bc, bu = counts(base)
    cur, cu = dict(bc), bu
    ck = vkeys(base)
    out = dict(before_unconn=bu, tried=0, kept=0, drc_before=bc, chain=0)
    depth_max = int(os.environ.get("BUNDLE_CHAIN", "0") or 0)   # E067: 0 = v1 behaviour
    tmp = Path(str(work) + ".n.kicad_pcb")
    wb = None
    if window:   # E069: end points of every open, from the board before any move
        pb0 = pcbnew.LoadBoard(str(work))

        def W(ia, ib):
            e = _ends(pb0, ia, ib)
            if not e[0] or not e[1]:
                return None
            mg = grow[0]
            return (min(e[0][0], e[1][0]) - mg, min(e[0][1], e[1][1]) - mg, max(e[0][0], e[1][0]) + mg,
                    max(e[0][1], e[1][1]) + mg)
    else:
        def W(ia, ib):
            return None
    grow = [3.0]
    for net, ia, ib in opens(base):
        grow[0] = 3.0
        if time.monotonic() - t0 > budget_s:
            break
        for d, sg in [(0.0, 0)] + list(tries):
            if time.monotonic() - t0 > budget_s:
                break
            m = Model(work, SCALE, CMIN, W(ia, ib))
            A, Bq = _ends(m.b, ia, ib)
            if not A or not Bq:
                log({"net": net, "why": "item gone"})
                break
            r = m.solve(net, A[:2], Bq[:2], 1500000, A[2], Bq[2])
            if window and r["reach"] in ("walled", "capped") and grow[0] < 8.0:   # grow the window once
                grow[0] = 8.0
                m = Model(work, SCALE, CMIN, W(ia, ib))
                A, Bq = _ends(m.b, ia, ib)
                r = m.solve(net, A[:2], Bq[:2], 1500000, A[2], Bq[2])
            if r["reach"] in ("walled", "capped"):
                log({"net": net, "reach": r["reach"]})
                break
            moved = 0
            if d:
                if r["reach"] == "free":
                    break
                done = set(r["members"])
                moved = shift_bundle(m.b, _one_wire(m.b, r["members"], r["path"]), d, sg)
                pcbnew.SaveBoard(str(tmp), m.b)
                _sidecars(work, tmp)
                m = Model(tmp, SCALE, CMIN, W(ia, ib))
                A, Bq = _ends(m.b, ia, ib)
                r = m.solve(net, A[:2], Bq[:2], 1500000, A[2], Bq[2])
                depth = 1
                while r["reach"] == "bundle" and depth <= depth_max - 1 and time.monotonic() - t0 <= budget_s:
                    nxt = [u for u in r["members"] if u not in done]   # the neighbours the shift ran into
                    if not nxt:
                        break
                    done |= set(nxt)
                    moved += shift_bundle(m.b, _one_wire(m.b, nxt, r["path"]), d, sg)
                    depth += 1
                    pcbnew.SaveBoard(str(tmp), m.b)
                    _sidecars(work, tmp)
                    m = Model(tmp, SCALE, CMIN, W(ia, ib))
                    A, Bq = _ends(m.b, ia, ib)
                    r = m.solve(net, A[:2], Bq[:2], 1500000, A[2], Bq[2])
                if depth > 1:
                    out["chain"] = max(out["chain"], depth)
            if r["reach"] != "free":
                log({"net": net, "shift": d * sg, "moved": moved, "reach": r["reach"], "kept": False})
                continue
            lay(m.b, net, A[:2], Bq[:2], r["path"])
            pcbnew.SaveBoard(str(tmp), m.b)
            _sidecars(work, tmp)
            refill(tmp)
            rep = drc(tmp)
            nc, nu = counts(rep)
            nk = vkeys(rep)
            worse = {k: v for k, v in nc.items() if v > cur.get(k, 0)}
            out["tried"] += 1
            ok = not worse and nu < cu
            if os.environ.get("BUNDLE_DUMP_REJECTS") == "1":
                from .lay import LAST_DUMP as _LD
                log({"net": net, "dump": [dict(x, cell=m.cell, kept=ok) for x in _LD]})
            log({"net": net, "shift": d * sg, "moved": moved, "reach": r["reach"], "kept": ok, "worse": worse,
                 "unconn": [cu, nu], "new_by_obj": vdelta(nk, ck)})
            if ok:
                shutil.copyfile(tmp, work)
                cur, cu, ck = nc, nu, nk
                out["kept"] += 1
                break
    from .shift import STATS as _SS
    out.update(shift_vias=dict(_SS), after_unconn=cu, drc_after=cur, seconds=round(time.monotonic() - t0, 1))
    return out
