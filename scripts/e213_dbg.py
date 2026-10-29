"""E213: why does the first wire of bundle B (argv[2]) find no path? flood fill from start on the mask."""
import sys, json
sys.path.insert(0, 'router/core'); sys.path.insert(0, 'router/escape')
import numpy as np
from scipy.ndimage import label
import guided as G, ribbons as R, e197_stubs as S
src, planf, bi = sys.argv[1], sys.argv[2], int(sys.argv[3])
plan = json.load(open(planf)); bd = plan['bundles'][bi]
c = S.Ctx(src); ob = G.Obst(c)
n = bd['wires']
for wi in range(min(n, 2)):
    pa = R.find_pad(c, bd['ends_a'][wi], bd['nets'][wi]); pb = R.find_pad(c, bd['ends_b'][wi], bd['nets'][wi])
    p0, p1 = S.mm(pa.GetPosition()), S.mm(pb.GetPosition())
    x0 = min(p0[0], p1[0]) - 3; y0 = min(p0[1], p1[1]) - 3
    nx = int((abs(p0[0]-p1[0]) + 6) / G.H) + 2; ny = int((abs(p0[1]-p1[1]) + 6) / G.H) + 2
    w = c.width_of(bd['nets'][wi]) / S.MM
    mw, mv = G.build_masks(ob, x0, y0, nx, ny, bd['nets'][wi], w, c.via_d/S.MM, c.clr/S.MM, c.edge_clr/S.MM, [], [])
    for name, p in (('start', p0), ('goal', p1)):
        s = (int(round((p[0]-x0)/G.H)), int(round((p[1]-y0)/G.H)))
        for li in (0, 1):
            m = mw[li].copy(); m[max(s[0]-1,0):s[0]+2, max(s[1]-1,0):s[1]+2] = False
            lab, k = label(~m)
            reg = lab[s]
            print(wi, name, 'layer', li, 'padlayer', R.pad_layer(pa if name=='start' else pb), 'size_cells', int((lab == reg).sum()) if reg else 0, 'of', nx*ny, 'start blocked-ring', int(mw[li][s[0]-4:s[0]+5, s[1]-4:s[1]+5].sum()), 'pos', [round(v,2) for v in p])
    s = (int(round((p0[0]-x0)/G.H)), int(round((p0[1]-y0)/G.H)))
    m = mw[0].copy(); m[max(s[0]-1,0):s[0]+2, max(s[1]-1,0):s[1]+2] = False
    lab, k = label(~m); reg = lab == lab[s]
    ii, jj = np.where(reg)
    print('region bbox mm', round(x0+ii.min()*G.H,2), round(y0+jj.min()*G.H,2), round(x0+ii.max()*G.H,2), round(y0+jj.max()*G.H,2))
    # nearest blocking pads around region
    for (box, nm, onf, onb, hole) in ob.pads:
        if box[2] > x0+ii.min()*G.H-1 and box[0] < x0+ii.max()*G.H+1 and box[3] > y0+jj.min()*G.H-1 and box[1] < y0+jj.max()*G.H+1:
            print('  pad', [round(v,2) for v in box], nm, hole and [round(v,2) for v in hole])
    break
cx, cy = s
for jj_ in range(cy-80, cy+120, 4):
    row = ''
    for ii_ in range(cx-120, cx+120, 3):
        if not (0 <= ii_ < nx and 0 <= jj_ < ny): row += '?'; continue
        row += '#' if mw[0][ii_, jj_] else ('.' if reg[ii_, jj_] else 'o')
    print(row)
