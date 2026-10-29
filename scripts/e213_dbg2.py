"""E213: flood the real window (as lay_bundle builds it) for wire 0 of bundle argv[3]: sizes of start/goal regions"""
import sys, json
sys.path.insert(0, 'router/core'); sys.path.insert(0, 'router/escape')
import numpy as np
from scipy.ndimage import label
import guided as G, ribbons as R, e197_stubs as S
src, planf, bi = sys.argv[1], sys.argv[2], int(sys.argv[3])
plan = json.load(open(planf)); bd = plan['bundles'][bi]
c = S.Ctx(src); ob = G.Obst(c)
for wi in range(bd['wires']):
    pa = R.find_pad(c, bd['ends_a'][wi], bd['nets'][wi]); pb = R.find_pad(c, bd['ends_b'][wi], bd['nets'][wi])
    p0, p1 = S.mm(pa.GetPosition()), S.mm(pb.GetPosition())
    allp = [p0, p1]
    for pd_ in (pa, pb):
        fb = pd_.GetParentFootprint().GetBoundingBox(False, False)
        allp += [(fb.GetX()/S.MM, fb.GetY()/S.MM), (fb.GetRight()/S.MM, fb.GetBottom()/S.MM)]
    x0 = min(q[0] for q in allp) - G.MARGIN; y0 = min(q[1] for q in allp) - G.MARGIN
    nx = int((max(q[0] for q in allp) + G.MARGIN - x0)/G.H) + 2; ny = int((max(q[1] for q in allp) + G.MARGIN - y0)/G.H) + 2
    w = c.width_of(bd['nets'][wi]) / S.MM
    mw, mv = G.build_masks(ob, x0, y0, nx, ny, bd['nets'][wi], w, c.via_d/S.MM, c.clr/S.MM, c.edge_clr/S.MM, [], [])
    s = [(int(round((p[0]-x0)/G.H)), int(round((p[1]-y0)/G.H))) for p in (p0, p1)]
    out = []
    for nm, cc, p in (('A', s[0], pa), ('B', s[1], pb)):
        res = []
        for li in (0, 1):
            m = mw[li].copy(); m[max(cc[0]-1,0):cc[0]+2, max(cc[1]-1,0):cc[1]+2] = False
            lab, k = label(~m); reg = lab[cc]
            res.append((int((lab == reg).sum()) if reg else 0, bool(reg and lab[s[1-('AB'.index(nm))]] == reg)))
        out.append((nm, R.pad_layer(p), res))
    print(wi, [round(v,1) for v in p0], [round(v,1) for v in p1], nx*ny, out)
    if wi == 0:
        import time
        lane = np.zeros(nx*ny, np.float32)
        l0 = [0, 1]; st0 = G.find_stub(c, pa, p0, l0, mw, x0, y0, nx, ny, c.width_of(bd['nets'][0]), [])
        st1 = G.find_stub(c, pb, p1, [0], mw, x0, y0, nx, ny, c.width_of(bd['nets'][0]), [])
        print('stubs', st0, st1)
        if st0 and st1:
            s = [(int(round((q[0][0]-x0)/G.H)), int(round((q[0][1]-y0)/G.H))) for q in (st0, st1)]
            mwb = [bytes(mw[0].ravel()), bytes(mw[1].ravel())]
            G.MAXPOPS = 3000000
            t = time.time()
            path, why = G.astar(mwb, bytes(mv.ravel()), lane.tolist(), s[0], s[1], [st0[1]], [st1[1]], nx, ny, 0.3, 5.0, 0.0)
            print(why, len(path) if path else None, round(time.time()-t, 1), 'layers', sorted({q[0] for q in path}) if path else '')
        break
