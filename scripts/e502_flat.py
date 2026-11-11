import json, math, pcbnew
R = 'runs/builder/e492/'
OUT = 'runs/builder/e502/'
pl = json.load(open(R + 'plans/P/1efb10c525127ea8.json'))
Opl = json.load(open(R + 'plans/O/1efb10c525127ea8.json'))
KK = ['/Clocks & CRTC/KK%d' % k for k in range(3)]
b = pcbnew.LoadBoard(R + 'P/fr-work/input.kicad_pcb')
nm = 1e6


def pd(p, a, c):
    dx, dy = c[0] - a[0], c[1] - a[1]
    l = dx * dx + dy * dy
    t = 0 if l == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def sd(a, c, d, e):
    return min(pd(a, d, e), pd(c, d, e), pd(d, a, c), pd(e, a, c))


others = [s for s in pl['segments'] if s['net'] not in KK]
ovias = [v for v in pl.get('vias', []) if v['net'] not in KK]
board_tracks = []
for t in b.GetTracks():
    if t.GetClass() == 'PCB_TRACK' and t.GetNetname() not in KK:
        board_tracks.append(dict(net=t.GetNetname(), layer=t.GetLayerName(), w=t.GetWidth() / nm,
                                 a=(t.GetStart().x / nm, t.GetStart().y / nm), b=(t.GetEnd().x / nm, t.GetEnd().y / nm)))
others = others + board_tracks


def arm(segs, vias, layer):
    lid = b.GetLayerID(layer)
    pads = [p for p in b.GetPads() if p.IsOnLayer(lid)]
    res = {}
    for n in KK:
        ss = [s for s in segs if s['net'] == n]
        hp = hs = hv = 0
        for s in ss:
            w = s['w']
            mid = [(s['a'][0] + s['b'][0]) / 2, (s['a'][1] + s['b'][1]) / 2]
            cl = int((w / 2 + 0.2) * nm)
            if any(p.GetNetname() != n and any(p.HitTest(pcbnew.VECTOR2I(int(q[0] * nm), int(q[1] * nm)), cl) for q in (s['a'], s['b'], mid)) for p in pads):
                hp += 1
            if any(o['layer'] == layer and sd(s['a'], s['b'], o['a'], o['b']) < (w + o['w']) / 2 + 0.2 - 1e-3 for o in others if abs(o['a'][0] - mid[0]) < 40 and abs(o['a'][1] - mid[1]) < 40):
                hs += 1
        lens = [math.dist(s['a'], s['b']) for s in ss]
        res[n[-3:]] = dict(mm=round(sum(lens), 1), vias=len([v for v in vias if v['net'] == n]), pieces=len(ss),
                           mean_len=round(sum(lens) / max(1, len(lens)), 2), clash_pad=hp, clash_seg=hs)
    return res


Pk = [s for s in pl['segments'] if s['net'] in KK]
Pv = [v for v in pl.get('vias', []) if v['net'] in KK]
print('via keys', list(Pv[0].keys()) if Pv else None, 'n', len(Pv))
Ok = [s for s in Opl['segments'] if s['net'] in KK]
out = {}
for name, segs, vias in (('P', Pk, Pv), ('O', Ok, [])):
    out[name] = {L: arm([s for s in segs if s['layer'] == L], vias, L) for L in ('F.Cu', 'B.Cu')}
for name, L in (('P-F', 'F.Cu'), ('P-B', 'B.Cu')):
    flat = [dict(s, layer=L) for s in Pk]
    out[name] = {L: arm(flat, [], L)}
    pf = dict(pl, segments=[s for s in pl['segments'] if s['net'] not in KK] + flat,
              vias=[v for v in pl.get('vias', []) if v['net'] not in KK])
    json.dump(pf, open(OUT + name + '.json', 'w'))
json.dump(out, open(OUT + 'table.json', 'w'), indent=1)
for k, v in out.items():
    for L, r in v.items():
        for n, x in r.items():
            print(k, L, n, x)
