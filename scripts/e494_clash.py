import json, math, collections, pcbnew
R = 'runs/builder/e492/'
CL = 0.2


def segdist(a, b, c, d):
    def pd(p, a, b):
        ax, ay = a
        bx, by = b
        px, py = p
        dx, dy = bx - ax, by - ay
        L = dx * dx + dy * dy
        t = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
        return math.hypot(px - ax - t * dx, py - ay - t * dy)
    return min(pd(a, c, d), pd(b, c, d), pd(c, a, b), pd(d, a, b))


def clash(segs):
    g = collections.defaultdict(list)
    for i, s in enumerate(segs):
        for x in range(int(min(s['a'][0], s['b'][0]) - 1), int(max(s['a'][0], s['b'][0]) + 2)):
            for y in range(int(min(s['a'][1], s['b'][1]) - 1), int(max(s['a'][1], s['b'][1]) + 2)):
                g[(x, y)].append(i)
    seen = set()
    hit = collections.Counter()
    inv = set()
    for v in g.values():
        for i in v:
            for j in v:
                if i < j and (i, j) not in seen:
                    seen.add((i, j))
                    s, t = segs[i], segs[j]
                    if s['net'] == t['net'] or s['layer'] != t['layer']:
                        continue
                    if segdist(s['a'], s['b'], t['a'], t['b']) < (s['w'] + t['w']) / 2 + CL - 1e-3:
                        hit[(s['net'], t['net'])] += 1
                        inv.add(i)
                        inv.add(j)
    return sum(hit.values()), len(inv), hit


plan = json.load(open(R + 'plans/O/1efb10c525127ea8.json'))['segments']
n, inv, hit = clash(plan)
print('O plan pieces', len(plan), 'clashing pairs', n, 'pieces involved', inv)
kk = sum(c for (a, b), c in hit.items() if 'KK' in a or 'KK' in b)
print('pairs involving KK', kk, 'top', hit.most_common(3))
b = pcbnew.LoadBoard(R + 'P/fr-work/input.kicad_pcb')
segs = []
for t in b.GetTracks():
    if t.GetClass() == 'PCB_TRACK':
        segs.append({'net': t.GetNetname(), 'layer': t.GetLayerName(), 'w': t.GetWidth() / 1e6,
                     'a': (t.GetStart().x / 1e6, t.GetStart().y / 1e6),
                     'b': (t.GetEnd().x / 1e6, t.GetEnd().y / 1e6)})
n, inv, hit = clash(segs)
print('P input tracks', len(segs), 'clashing pairs', n, 'involved', inv)
