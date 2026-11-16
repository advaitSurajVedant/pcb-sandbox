import json, re, math

B = 'runs/eval/fr-keepout@v%d-e14-t1/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/s0/routed.kicad_pcb'


def vias(p):
    t = open(p).read()
    return [(float(m.group(1)), float(m.group(2))) for m in re.finditer(r'\(via\s+\(at ([-\d.]+) ([-\d.]+)\)', t)]


J = {v: json.load(open('runs/builder/e561/j%d.json' % v)) for v in (71, 72)}
V = {v: vias(B % v) for v in (71, 72)}


def key(o):
    return (o['net'], tuple(sorted([tuple(o['a']), tuple(o['b'])])))


K = {v: {key(o): o for o in J[v]['list']} for v in J}
new = [k for k in K[72] if k not in K[71]]
closed = [k for k in K[71] if k not in K[72]]
com = [k for k in K[72] if k in K[71]]
nets71 = {o['net'] for o in J[71]['list']}
nets72 = {o['net'] for o in J[72]['list']}


def dseg(p, a, b):
    ax, ay = a
    bx, by = b
    px, py = p
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def r2(p):
    return (round(p[0], 2), round(p[1], 2))


s71 = set(map(r2, V[71]))
s72 = set(map(r2, V[72]))
added = [p for p in V[72] if r2(p) not in s71]
removed = [p for p in V[71] if r2(p) not in s72]
rows = []
for k in new:
    o = K[72][k]
    rows.append(dict(net=o['net'], a=o['a'], b=o['b'], cls=o['class'], len=o['length'],
                     added_near=sum(1 for p in added if dseg(p, o['a'], o['b']) <= 2),
                     vias72_near=sum(1 for p in V[72] if dseg(p, o['a'], o['b']) <= 2),
                     vias71_near=sum(1 for p in V[71] if dseg(p, o['a'], o['b']) <= 2)))
out = dict(opens71=len(K[71]), opens72=len(K[72]), new=rows,
           closed=[dict(net=K[71][k]['net'], cls=K[71][k]['class']) for k in closed],
           common=len(com), vias71=len(V[71]), vias72=len(V[72]), added=len(added), removed=len(removed),
           nets_only72=sorted(nets72 - nets71), nets_only71=sorted(nets71 - nets72),
           cls71=J[71]['classes'], cls72=J[72]['classes'],
           tracks71=J[71]['tracks_mm'], tracks72=J[72]['tracks_mm'])
json.dump(out, open('runs/builder/e561/table.json', 'w'), indent=1)
print(dict((k, v) for k, v in out.items() if k not in ('new', 'closed')))
for r in rows:
    print(r)
print(len(closed), [K[71][k]['net'] + ':' + K[71][k]['class'] for k in closed])
