"""E448 s1: at the far ribbon decisions (E447 rows, ribbons of 2+ trunks) where does the corridor search (default flags,
plan stage only) send the ribbon, and could it have entered the part? Informational.
Run: /usr/bin/python3 scripts/e448_search.py"""
import json, math, collections, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, ROOT)
import pcbnew
from pathlib import Path
from router.bundle_core import core, corridor, draw, model, ribbons
from router.fr_keepout import plan_input, keepout


def setup(path):  # same as router/learn/order/headroom.setup (that module runs main() on import)
    d = plan_input.load(path, None)
    d["conns"], _ = core.same_net_conns(d["conns"], core.pad_nets(path))
    odd = core.odd_via_nets(path)
    d["conns"] = [c for c in d["conns"] if c["net"] not in odd]
    d["deadline"] = None
    core.canon_layers(d, path)
    d["mask_mm"] = keepout.pad_to_mask_mm(path)
    mn = keepout.board_minima(Path(path).with_suffix(".kicad_pro"))
    d["edge_mm"] = mn.get("min_copper_edge_clearance", 0.0)
    d["via"] = model.via_dims(Path(path).with_suffix(".kicad_pro"), mn)
    pitch = model.rule_pitch(d)
    return d, model.build_grid(d), ribbons.find_ribbons(d, pitch), pitch

INP = {'Aleste': 'data/boards/pcbench__Aleste-520EX_aleste/input.kicad_pcb',
       'karabas-nano': 'data/boards/pcbench__karabas-nano_karabas-nano-revB/input.kicad_pcb'}
S = [s for s in json.load(open('runs/builder/e447/rows.json'))['samples'] if s['n'] >= 2]


def pdist(p, pts):
    return min(math.dist(p, q) for q in pts) if pts else 1e9


rows, out = [], ['# E448 s1: where the corridor search sends ribbons at far decisions (informational; plan stage only, default flags)', '']
import time
T0 = time.time()
for name, path in INP.items():
    if sys.argv[1:] and name not in sys.argv[1:]:
        continue
    d, grid, rb, pitch = setup(path)
    print(name, 'setup done', round(time.time() - T0), len(rb), 'ribbons', flush=True)
    r = corridor.search(rb, grid, d["conns"], pitch, None, None, None)
    print(name, 'search done', round(time.time() - T0), flush=True)
    placed = {p["group"]: p for p in r["placed"]}
    NODRAW = 'nodraw' in sys.argv
    lanes = [] if NODRAW else draw.draw(d, rb, grid, r["placed"], d["conns"])[0]
    print(name, 'draw done', round(time.time() - T0), flush=True)
    made = {ln["conn"] for ln in lanes}
    netof = {c["id"]: c["net"] for c in d["conns"]}
    net_g = {}
    for gi, g in enumerate(rb):
        for cid in g["conns"]:
            net_g[netof[cid]] = gi
    b = pcbnew.LoadBoard(path)
    fps = {f.GetReference(): [(p.GetPosition().x / 1e6, p.GetPosition().y / 1e6) for p in f.Pads()] for f in b.GetFootprints()}
    cat = collections.Counter()
    for s in [x for x in S if x['board'] == name]:
        gi = net_g.get(s['net'])
        row = dict(board=name, net=s['net'], fp=s['fp'], n=s['n'], dmin_stored=s['dmin'])
        if gi is None or gi not in placed:
            row.update(cls='C', why='ribbon not in a placed corridor' if gi is not None else 'net not in any ribbon')
        else:
            pl = placed[gi]
            mids = [model.side_mid(grid, k) for k in pl["sides"]]
            need = pl["lanes"]
            pads = fps[s['fp']]
            cx = sum(p[0] for p in pads) / len(pads)
            cy = sum(p[1] for p in pads) / len(pads)
            rad = max(math.dist((cx, cy), p) for p in pads)
            dn = min(pdist(p, mids) for p in pads)
            lo = grid.cell_of(cx - rad, cy - rad)
            hi = grid.cell_of(cx + rad, cy + rad)
            caps = [grid.capacity(kind, pl["layer"], ix, iy) for ix in range(lo[0], hi[0] + 1)
                    for iy in range(lo[1], hi[1] + 1) for kind in ("h", "v")]
            capmax = max(caps) if caps else 0
            nfit = sum(1 for c in caps if c >= need)
            laid = None if NODRAW else all(c in made for c in rb[gi]["conns"])
            row.update(need=need, layer=pl["layer"], dnear=round(dn, 1), rad=round(rad, 1), capmax=capmax,
                       sides_fit=nfit, sides_all=len(caps), laid=laid)
            if dn <= grid.cell * 1.5 + 0.5 * rad:
                row.update(cls='A', why='path reaches part' + ('' if laid else '; ribbon not laid'))
            elif nfit == 0:
                row.update(cls='B1', why='capacity: no side at the part fits %d lanes (max %d)' % (need, capmax))
            else:
                row.update(cls='B2', why='sides fit but path avoids (cost/other)')
        cat[row['cls']] += 1
        rows.append(row)
    out.append('## %s: far decisions with ribbons of 2+: %d; classes %s; corridors placed %d, left %d; cell %.2f mm'
               % (name, sum(cat.values()), dict(cat), len(r["placed"]), len(r["left"]), grid.cell))
    npool = sum(1 for pl in r['placed'] if any(grid.capacity(*k) < pl['lanes'] for k in pl['sides']))
    out.append('  placed decisions relying on pooled sides: %d of %d' % (npool, len(r['placed'])))
    for c in ('A', 'B1', 'B2', 'C'):
        for x in [x for x in rows if x['board'] == name and x['cls'] == c][:5]:
            out.append('  %s %s@%s n=%s %s' % (c, x['net'], x['fp'], x['n'], {k: v for k, v in x.items() if k in (
                'dnear', 'rad', 'capmax', 'sides_fit', 'sides_all', 'laid', 'why')}))
tag = (sys.argv[1].replace('-', '_') if len(sys.argv) > 1 else 'all') + '_f' + os.environ.get('PCB_E448', '0')
json.dump(rows, open('runs/builder/e448/rows_%s.json' % tag, 'w'), indent=0)
open('runs/builder/e448/s1_%s.md' % tag, 'w').write('\n'.join(out) + '\n')
print('\n'.join(out)[:3500])
