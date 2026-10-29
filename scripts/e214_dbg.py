import sys, json
sys.path.insert(0, 'router/core')
import trunk as T, guided as G, e197_stubs as S
idx = int(sys.argv[1])
E = 'runs/builder/e209'
plan = json.load(open(E + '/pcbench__karabas-nano_karabas-nano-revB/plan.json'))
c = S.Ctx(E + '/rib/input.kicad_pcb'); ob = G.Obst(c)
bd = plan['bundles'][idx]
orig2 = G.build_masks
def bm(ob_, x0, y0, nx, ny, net, w, via_d, clr, eclr, a, vs):
    mw, mv = orig2(ob_, x0, y0, nx, ny, net, w, via_d, clr, eclr, a, vs)
    if a:
        print('w', w, 'clr', clr, 'nacc', len(a), 'H', G.H, 'accs', [(l, [round(q, 2) for q in p0], [round(q, 2) for q in p1]) for l, p0, p1, _, _ in a[:3]])
        for gx, gy in [(157.25, 64.18)]:
            i0, j0 = int(round((gx-x0)/G.H)), int(round((gy-y0)/G.H))
            for dj in range(-12, 6):
                print('%3d' % dj, ''.join('#' if mw[1][i0+di, j0+dj] else '.' for di in range(-30, 31)))
        sys.exit(0)
    return mw, mv
G.build_masks = bm
w, vv, rep = T.lay_bundle(c, ob, bd, [], [], [], plan['grid'], dict(b=0.3, v=5.0, k=0.0, d=0.0))
