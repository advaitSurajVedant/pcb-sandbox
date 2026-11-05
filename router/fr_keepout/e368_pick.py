"""E368: per-bundle pick. Lay a bundle with sibling lanes reserved (RESF); if any wire fails, undo it and lay the bundle plain (SW1T);
keep the arm with more of the bundle's own side-by-side mm (adjacent pin-order pairs, each clipped to the designer's own).
Turned on by E368_PICK=1 in lane_ribbon_lay. Result dict gets "e368": arm kept, mm of each arm, seconds."""
import importlib.util
import os as _os
import sys
import time as _t
from pathlib import Path

from router.fr_keepout import e340_replay_lay as _e340

_SBS = []


def _sbs_fn():
    if not _SBS:
        sp = importlib.util.spec_from_file_location("autopsy_e368", Path(__file__).resolve().parents[2] / "tools/autopsy.py")
        mod = importlib.util.module_from_spec(sp)
        sys.modules["autopsy_e368"] = mod
        sp.loader.exec_module(mod)
        _SBS.append(mod._side_by_side)
    return _SBS[0]


def sbs_mm(C, DT, res):
    sbs = _sbs_fn()
    uw = res["uw"]
    w = C.w
    nx, ny = -C.uy, C.ux
    own = {}
    for wd in res["wires"]:
        net = uw[wd["k"]][2].GetNetname()
        segs = []
        for pts, L in ((wd["pts"], wd["layer"]), (wd.get("pts2"), wd.get("layer2"))):
            pts = pts or []
            for a, b in zip(pts, pts[1:]):
                segs.append((a[0], a[1], b[0], b[1], w, int(L)))
        own[net] = segs
    order = sorted(uw, key=lambda u: (C.tomm(u[2].GetPosition().x) - C.cn[0]) * nx + (C.tomm(u[2].GetPosition().y) - C.cn[1]) * ny)
    nets = [u[2].GetNetname() for u in order]
    des = {n_: [(s[0], s[1], s[2], s[3], w, int(s[4])) for s in DT.get(n_, {}).get("seg", []) if s[4] in (C.F_Cu, C.B_Cu)] for n_ in nets}
    tot = 0.0
    for x, y in zip(nets, nets[1:]):
        tot += min(sbs(own.get(x), own.get(y), pitch=C.pe), sbs(des[x], des[y], pitch=C.pe))
    return tot


def lay_group_pick(C, DT, arm):
    keys = ("E360_RESERVE", "E360_FIX")
    old = {k: _os.environ.get(k) for k in keys}
    try:
        _os.environ["E360_RESERVE"] = "1"
        _os.environ["E360_FIX"] = "1"
        t0 = _t.time()
        r1 = _e340.lay_group(C, DT, arm)
        s1 = _t.time() - t0
        if len(r1["wires"]) >= len(r1["uw"]):
            r1["e368"] = dict(arm="reserved", tried_plain=False, s_res=round(s1, 1))
            return r1
        _os.environ["E360_RESERVE"] = "0"
        _os.environ["E360_FIX"] = "0"
        t0 = _t.time()
        r2 = _e340.lay_group(C, DT, arm)
        s2 = _t.time() - t0
    finally:
        for k, v in old.items():
            if v is None:
                _os.environ.pop(k, None)
            else:
                _os.environ[k] = v
    m1 = sbs_mm(C, DT, r1) if r1["wires"] else 0.0
    m2 = sbs_mm(C, DT, r2) if r2["wires"] else 0.0
    best = r1 if m1 > m2 else r2
    best["e368"] = dict(arm="reserved" if best is r1 else "plain", tried_plain=True, mm_res=round(m1, 1), mm_plain=round(m2, 1),
                        wires_res=len(r1["wires"]), wires_plain=len(r2["wires"]), n=len(r1["uw"]), s_res=round(s1, 1), s_plain=round(s2, 1))
    if best.get("e360") is None:
        best["e360"] = r1.get("e360")
    return best
