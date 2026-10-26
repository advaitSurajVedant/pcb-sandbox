"""E137 step 1: (a) oracle: share of v40's own window copper the exact-geometry field accepts; (b) put-back sanity:
lift each window's copper, re-lay in v40's order with each net's own width/clearance. usage (system python):
e137_step1.py <short> [max_opens] [res] [tol_mm]. Output runs/builder/e137/<short>.json"""
import glob
import json
import os
import shutil
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, ROOT + "/scripts")
import e134_relay as E  # noqa: E402  (chdir ROOT, env flags)
import pcbnew  # noqa: E402
from router.bundle_finish import finish as F  # noqa: E402
from router.bundle_finish.exact import Field  # noqa: E402
from router.bundle_finish.lay import lay  # noqa: E402

MM = 1e6


def box_of(win, pc, openc, pad=4.0):
    xs = [p[0] for n in win for p in pc[n]] + [openc[0][0], openc[1][0]]
    ys = [p[1] for n in win for p in pc[n]] + [openc[0][1], openc[1][1]]
    return (min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad)


def main(short, maxopen=99, res=0.025, tol=0.0):
    t0 = time.monotonic()
    a = json.load(open([x for x in glob.glob(E.AUT + "pcbench__*.json") if E.NAMES[short] in x][0]))
    src = E.ROOT + "/" + a["routed"]
    O = ROOT + "/runs/builder/e137/"
    os.makedirs(O, exist_ok=True)
    evo = O + short + ".evo.kicad_pcb"
    shutil.copyfile(src, evo)
    F._sidecars(src, evo)
    base = pcbnew.LoadBoard(src)
    E.STUBS.update(E.stubs(base))
    zn = E.zone_nets(base)
    # nets with copper on an inner layer stay fixed: the engine lays F.Cu/B.Cu only, so lifting them would leave dangling inner wires
    zn |= {t.GetNetname() for t in base.GetTracks() if t.GetClass() == "PCB_TRACK" and t.GetLayer() not in (pcbnew.F_Cu, pcbnew.B_Cu)}
    npads = {}
    for fp in base.GetFootprints():
        for pd in fp.Pads():
            npads[pd.GetNetname()] = npads.get(pd.GetNetname(), 0) + 1
    todo = [it for it in a["list"] if it["class"] == "wires"]
    seen, rows = set(), []
    orc = {"seg": [0, 0, 0, 0], "via": [0, 0, 0, 0]}   # total, ok@0, ok@0.5res, ok@1res
    for it in todo:
        net = it["net"]
        win, v40, bund, fixed = E.window_of(src, net, it["blockers"], zn, npads)
        key = tuple(sorted(win))
        if len(rows) >= maxopen:
            break
        if key in seen or not win:
            continue
        seen.add(key)
        openc = tuple(E._end(net, it[k]) for k in ("a", "b"))
        pc = {n: E.net_pads(base, n) for n in win}
        box = box_of(win, pc, openc)
        row = dict(net=net, win=win, t=0)
        t1 = time.monotonic()
        fl = Field(base, box, res)
        ws = set(win)
        w_orc = {"seg": [0, 0, 0, 0], "via": [0, 0, 0, 0]}
        worst = None
        for t in base.GetTracks():
            if t.GetNetname() not in ws or t.m_Uuid.AsString() in E.STUBS:
                continue
            k = "via" if t.GetClass() == "PCB_VIA" else "seg"
            r = fl.check_via(t, 0) if k == "via" else fl.check_track(t, 0)
            w = r[1]
            w_orc[k][0] += 1
            for q, tl in ((1, 0.0), (2, res / 2), (3, res)):
                if w >= -tl:
                    w_orc[k][q] += 1
            if w < -res and (worst is None or w < worst[0]):
                worst = (round(w, 3), t.GetNetname(), k, str(getattr(fl, "last_xy", None)), t.GetWidth() / MM)
        for k in orc:
            for q in range(4):
                orc[k][q] += w_orc[k][q]
        row["oracle"] = w_orc
        row["worst"] = worst
        del fl
        # put-back on the evolving board
        b = pcbnew.LoadBoard(evo)
        for t in list(b.GetTracks()):
            if t.GetNetname() in ws and t.m_Uuid.AsString() not in E.STUBS:
                b.RemoveNative(t)
        fl = Field(b, box, res)
        conns = []
        for n in v40:
            for p, q in E.mst(pc[n]):
                conns.append((n, p, q))
        laid, fail = 0, None
        for n, p, q in conns:
            r = fl.solve(n, p[:2], q[:2], p[2], q[2], tol=tol)
            if r["reach"] != "free":
                fail = dict(net=n, reach=r["reach"], a=p, b=q)
                break
            made = lay(b, n, p[:2], q[:2], r["path"])
            for m in list(made):   # a via on top of the net's own via: keep one
                if m.GetClass() == "PCB_VIA" and any(
                        o.m_Uuid.AsString() != m.m_Uuid.AsString() and o.GetClass() == "PCB_VIA" and o.GetNetname() == n and o.GetPosition() == m.GetPosition()
                        for o in b.GetTracks()):
                    b.RemoveNative(m)
                    made.remove(m)
            for m in made:
                fl.stamp(m)
            laid += 1
        row.update(laid=laid, total=len(conns), fail=fail, whole=(laid == len(conns) and laid > 0))
        if row["whole"]:
            pcbnew.SaveBoard(evo, b)
        row["t"] = round(time.monotonic() - t1)
        rows.append(row)
        print(json.dumps(dict(net=net, win=len(win), laid=laid, total=len(conns), fail=fail, orc=w_orc, t=row["t"])), flush=True)
        json.dump(dict(rows=rows, oracle=orc), open(O + short + ".part.json", "w"))
    bref = O + short + ".base.kicad_pcb"   # baseline refilled the same way as the result
    shutil.copyfile(src, bref)
    F._sidecars(src, bref)
    F.refill(bref)
    base_drc = F.drc(bref)
    bk = F.vkeys(base_drc)
    F.refill(evo)
    r = F.drc(evo)
    c, u = F.counts(r)
    nd = F.vdelta(F.vkeys(r), bk)
    detail = [dict(t=v["type"], items=[(i.get("description") or "")[:60] + str(i.get("pos")) for i in v.get("items") or []])
              for v in r.get("violations") or [] if v["type"] in ("shorting_items", "holes_co_located", "clearance", "hole_clearance")
              and any(k.startswith(v["type"]) for k in nd)][:14]
    json.dump(detail, open(O + short + ".detail.json", "w"), indent=1)
    whole = sum(1 for r_ in rows if r_["whole"])
    out = dict(board=short, windows=len(rows), whole=whole, oracle=orc, unconnected=u, base_unconnected=F.counts(base_drc)[1],
               new_drc=F.vdelta(F.vkeys(r), bk), res=res, tol=tol, seconds=round(time.monotonic() - t0), rows=rows)
    json.dump(out, open(O + short + ".json", "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 99, float(sys.argv[3]) if len(sys.argv) > 3 else 0.025,
         float(sys.argv[4]) if len(sys.argv) > 4 else 0.0)
