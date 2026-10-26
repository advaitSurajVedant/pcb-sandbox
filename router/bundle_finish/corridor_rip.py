"""E115 (default off): free an open connection blocked by other nets' wires by ripping the blocking wires out together
with their bundle (D003), re-laying them on a legal route, and only then laying the open connection.

  arm "corridor": the blockers' reroute uses the corridor network's per-net map as step cost: cost = step * (1 + LAM * pen),
                  pen = -log(p + 1e-3) on the planner tile under the cell (npz made by scripts/e115_pens.sh);
  arm "plain":    same steps, same order, cost = step (shortest path).
The free connection's path is held as a reserved strip while the blockers move (a via of it is not laid yet).
A move is kept only if our DRC shows no new violation, the open count drops and tools/autopsy.py partial rises.
Run with /usr/bin/python3 (pcbnew). corridor_rip(src, dst, arm, npz, budget_s, log, partial_fn) -> dict
"""
import json
import math
import os
import shutil
import time
from pathlib import Path

import numpy as np
import pcbnew
from scipy.ndimage import binary_dilation

from .blocked import Model, MM
from .finish import SCALE, CMIN, _sidecars, drc, counts, vkeys, vdelta, opens, _ends, refill
from .lay import lay

LAM = float(os.environ.get("E115_LAM", "0.5"))
PEN_MAX = 6.91
MARGIN = 3.0
MAX_WIN_MM2 = float(os.environ.get("E115_MAX_WIN", "4000"))


def _key(p, ly):
    return (round(p.x / 1e4), round(p.y / 1e4), ly)


class Wires:
    """Wire pieces of a board: maximal chains of one net's tracks on one layer, ended by a pad, a via, a junction or a stub."""

    def __init__(self, b):
        self.b = b
        self.tr = {}
        self.at = {}
        for t in b.GetTracks():
            if t.GetClass() != "PCB_TRACK":
                continue
            ly = 0 if t.GetLayer() == pcbnew.F_Cu else 1 if t.GetLayer() == pcbnew.B_Cu else None
            if ly is None:
                continue
            u = t.m_Uuid.AsString()
            self.tr[u] = (t, ly)
            for p in (t.GetStart(), t.GetEnd()):
                self.at.setdefault((t.GetNetname(),) + _key(p, ly), []).append(u)
        self.term = {}
        for t in b.GetTracks():
            if t.GetClass() == "PCB_VIA":
                self.term[(t.GetNetname(),) + _key(t.GetPosition(), 0)[:2]] = "via"
        self.pads = [(pd.GetNetname(), pd) for fp in b.GetFootprints() for pd in fp.Pads()]

    def _terminal(self, net, p, ly):
        if (net,) + _key(p, ly)[:2] in self.term:
            return "via"
        if len(self.at.get((net,) + _key(p, ly), [])) != 2:
            for n, pd in self.pads:
                if n == net and pd.HitTest(p):
                    return "pad"
            return "junction"
        for n, pd in self.pads:
            if n == net and pd.HitTest(p):
                return "pad"
        return None

    def wire(self, u):
        """-> (segment uuids, endA(x,y,layer or None), endB) of the wire piece holding segment u, or None."""
        t0, ly = self.tr[u]
        net = t0.GetNetname()
        segs = [u]
        ends = []
        for first in (t0.GetStart(), t0.GetEnd()):
            cur, p = u, first
            while True:
                tm = self._terminal(net, p, ly)
                if tm:
                    ends.append((p.x / MM, p.y / MM, None if tm == "via" else ly))
                    break
                nxt = [v for v in self.at[(net,) + _key(p, ly)] if v != cur]
                if not nxt or nxt[0] in segs:
                    return None
                cur = nxt[0]
                segs.append(cur)
                t = self.tr[cur][0]
                p = t.GetEnd() if _key(t.GetStart(), ly) == _key(p, ly) else t.GetStart()
        return segs, ends[0], ends[1]


def _tile_maps(m, npz, net):
    """(2,nx,ny) step multiplier and (nx,ny) via add-on from the net's tile map, or None."""
    k = "n:" + net
    if npz is None or k not in npz.files:
        return None
    gx0, gy0, T, W, H = json.loads(str(npz["grid"]))
    a = npz[k].astype(np.float32)   # 3,H,W
    xs = np.clip(((m.x0 + (np.arange(m.nx) + .5) * m.cell - gx0) / T).astype(int), 0, W - 1)
    ys = np.clip(((m.y0 + (np.arange(m.ny) + .5) * m.cell - gy0) / T).astype(int), 0, H - 1)
    pen = [np.minimum(a[i][np.ix_(ys, xs)].T, PEN_MAX) for i in range(3)]   # nx,ny
    return np.stack([1 + LAM * pen[0], 1 + LAM * pen[1]]), LAM * pen[2] * 4


def _reserve(m, path, net):
    """Walls for other nets around the open connection's planned path (tracks) and its layer changes (vias)."""
    h = np.zeros((2, m.nx, m.ny), bool)
    for i, (x, y, ly) in enumerate(path):
        cx, cy = int((x - m.x0) / m.cell), int((y - m.y0) / m.cell)
        if 0 <= cx < m.nx and 0 <= cy < m.ny:
            h[ly, cx, cy] = True
            if i and path[i - 1][2] != ly:
                h[:, cx, cy] = True
    r1 = int(math.ceil((m.w + m.c) / m.cell))
    r2 = int(math.ceil((m.via / 2 + m.w / 2 + m.c) / m.cell))
    out = np.zeros_like(h)
    for ly in (0, 1):
        for rr, mask in ((r1, h[ly]), (r2, None)):
            if mask is None:
                continue
            yy, xx = np.ogrid[-rr:rr + 1, -rr:rr + 1]
            out[ly] |= binary_dilation(mask, structure=(xx * xx + yy * yy <= rr * rr))
    vm = h[0] & h[1]
    if vm.any():
        yy, xx = np.ogrid[-r2:r2 + 1, -r2:r2 + 1]
        v = binary_dilation(vm, structure=(xx * xx + yy * yy <= r2 * r2))
        out[0] |= v
        out[1] |= v
    return out


def _window(boxes):
    x0, y0 = min(b[0] for b in boxes) - MARGIN, min(b[1] for b in boxes) - MARGIN
    x1, y1 = max(b[2] for b in boxes) + MARGIN, max(b[3] for b in boxes) + MARGIN
    return (x0, y0, x1, y1)


def attempt(work, tmp, net, ia, ib, arm, npz, log):
    """Try to free one open on a copy at tmp. Returns dict(ok, why, moves, bundle, ...)."""
    m = Model(work, SCALE, CMIN)
    A, B = _ends(m.b, ia, ib)
    if not A or not B:
        return dict(ok=False, why="item gone")
    r = m.solve(net, A[:2], B[:2], 1500000, A[2], B[2])
    if r["reach"] != "bundle":
        return dict(ok=False, why=r["reach"])
    wr = Wires(m.b)
    pieces, seen, unk = [], set(), 0
    for u in r["members"]:
        if u in seen:
            continue
        w = wr.wire(u)
        if not w:
            unk += 1
            continue
        seen |= set(w[0])
        pieces.append((wr.tr[u][0].GetNetname(), w))
    if unk or not pieces:
        return dict(ok=False, why="blocker wire not a clean chain", n_unk=unk)
    # order: longest wire first (same for both arms)
    def L(p):
        return sum(math.dist((wr.tr[s][0].GetStart().x / MM, wr.tr[s][0].GetStart().y / MM),
                             (wr.tr[s][0].GetEnd().x / MM, wr.tr[s][0].GetEnd().y / MM)) for s in p[1][0])
    pieces.sort(key=lambda p: (-L(p), p[1][0][0]))
    boxes = [(min(A[0], B[0]), min(A[1], B[1]), max(A[0], B[0]), max(A[1], B[1]))]
    for _, (segs, e1, e2) in pieces:
        boxes.append((min(e1[0], e2[0]), min(e1[1], e2[1]), max(e1[0], e2[0]), max(e1[1], e2[1])))
    win = _window(boxes)
    if (win[2] - win[0]) * (win[3] - win[1]) > MAX_WIN_MM2:
        return dict(ok=False, why="window too big")
    nseg = sum(len(p[1][0]) for p in pieces)
    info = dict(n_wires=len(pieces), n_segs=nseg, bundle_move=len(pieces) >= 2, n_bundles=r["n_bundles"])
    b = m.b
    # rip the blockers out
    uu = {t.m_Uuid.AsString(): t for t in b.GetTracks()}
    for _, (segs, _, _) in pieces:
        for s in segs:
            b.Remove(uu[s])
    pcbnew.SaveBoard(str(tmp), b)
    _sidecars(work, tmp)
    m2 = Model(tmp, SCALE, CMIN, win)
    A, B = _ends(m2.b, ia, ib)
    r2 = m2.solve(net, A[:2], B[:2], 1500000, A[2], B[2])
    if r2["reach"] != "free":
        return dict(ok=False, why="open not free after rip: " + r2["reach"], **info)
    path = r2["path"]
    res = _reserve(m2, path, net)
    b = m2.b
    prior_used = 0
    for bn, (segs, e1, e2) in pieces:
        mm = Model(tmp, SCALE, CMIN, win)
        cm = vc = None
        if arm == "corridor":
            tm = _tile_maps(mm, npz, bn)
            if tm:
                cm, vc = tm
                prior_used += 1
        rr = mm.solve(bn, e1[:2], e2[:2], 1500000, e1[2], e2[2], strict=True, extra_hard=res, costmap=cm, viacost=vc)
        if rr["reach"] != "free":
            return dict(ok=False, why="blocker %s no legal reroute: %s" % (bn, rr["reach"]), **info)
        lay(mm.b, bn, e1[:2], e2[:2], rr["path"])
        pcbnew.SaveBoard(str(tmp), mm.b)
        _sidecars(work, tmp)
    m3 = Model(tmp, SCALE, CMIN, win)
    A, B = _ends(m3.b, ia, ib)
    r3 = m3.solve(net, A[:2], B[:2], 1500000, A[2], B[2])
    if r3["reach"] != "free":
        return dict(ok=False, why="open blocked after moves: " + r3["reach"], **info)
    lay(m3.b, net, A[:2], B[:2], r3["path"])
    pcbnew.SaveBoard(str(tmp), m3.b)
    _sidecars(work, tmp)
    return dict(ok=True, prior_used=prior_used, **info)


def attempt_isolated(work, tmp, net, ia, ib, arm, npz_path, log):
    """attempt() in a fresh interpreter: pcbnew boards that lose tracks leak and corrupt later loads in one process, and a
    fork after the zone filler's threads deadlocks."""
    import subprocess
    import sys
    try:
        r = subprocess.run([sys.executable, "-m", "router.bundle_finish.corridor_rip", json.dumps([str(work), str(tmp), net, ia, ib, arm, npz_path])],
                           capture_output=True, text=True, timeout=float(os.environ.get("E115_CHILD_S", "240")))
        return json.loads(r.stdout.strip().splitlines()[-1])
    except subprocess.TimeoutExpired:
        return dict(ok=False, why="child timeout")
    except Exception as e:  # noqa: BLE001
        return dict(ok=False, why="child died %s" % repr(e)[:80])


def corridor_rip(src, dst, arm, npz_path, budget_s, log, partial_fn=None, inp=None):
    t0 = time.monotonic()
    work = Path(dst)
    shutil.copyfile(src, work)
    _sidecars(src, work)
    refill(work)
    base = drc(work)
    cur, cu = counts(base)[0], counts(base)[1]
    ck = vkeys(base)
    npz = np.load(npz_path) if (arm == "corridor" and npz_path) else None
    tmp = Path(str(work) + ".n.kicad_pcb")
    ps = partial_fn(work, inp) if partial_fn else None
    out = dict(arm=arm, before_unconn=cu, drc_before=cur, partial_before=ps, tried=0, kept=0, wires_opens=0, moves=[])
    for net, ia, ib in opens(base):
        if time.monotonic() - t0 > budget_s:
            break
        try:
            res = attempt_isolated(work, tmp, net, ia, ib, arm, npz_path if arm == "corridor" else None, log)
        except Exception as e:  # noqa: BLE001
            if os.environ.get("E115_TB"):
                raise
            res = dict(ok=False, why="error %s" % repr(e)[:120])
        ev = dict(net=net, **{k: v for k, v in res.items() if k != "ok"})
        if res.get("why", "").startswith(("walled", "capped", "free", "item")):
            ev["kept"] = False
            log(ev)
            continue
        out["wires_opens"] += 1
        if not res["ok"]:
            ev["kept"] = False
            log(ev)
            continue
        refill(tmp)
        rep = drc(tmp)
        nc, nu = counts(rep)
        nk = vkeys(rep)
        worse = {k: v for k, v in nc.items() if v > cur.get(k, 0)}
        out["tried"] += 1
        ok = not worse and nu < cu
        pn = None
        if ok and partial_fn:
            pn = partial_fn(tmp, inp)
            ok = pn is not None and ps is not None and pn["score"] > ps["score"]
        ev.update(kept=ok, worse=worse, unconn=[cu, nu], new_by_obj=vdelta(nk, ck), partial=[ps and ps["score"], pn and pn["score"]])
        log(ev)
        out["moves"].append(dict(net=net, kept=ok, n_wires=res["n_wires"], bundle_move=res["bundle_move"], worse=worse))
        if ok:
            shutil.copyfile(tmp, work)
            cur, cu, ck = nc, nu, nk
            ps = pn if pn else ps
            out["kept"] += 1
    out.update(after_unconn=cu, drc_after=cur, partial_after=ps, seconds=round(time.monotonic() - t0, 1))
    return out


if __name__ == "__main__":
    import sys
    w, t, n, ia, ib, arm, npzp = json.loads(sys.argv[1])
    try:
        res = attempt(w, t, n, ia, ib, arm, np.load(npzp) if npzp else None, None)
    except Exception as e:  # noqa: BLE001
        res = dict(ok=False, why="error %s" % repr(e)[:120])
    print(json.dumps(res, default=str))
