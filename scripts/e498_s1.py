"""E498 s1: table A (what blocks B's 13 new opens) + table B (designer pattern). Informational, no job.
Run: /usr/bin/python3 scripts/e498_s1.py"""
import csv, json, math, re, pcbnew
mm = pcbnew.ToMM
E = 'runs/builder/e497/'
held = [r['net'] for r in csv.DictReader(open(E + 's3_split.csv'))]
heldset = set(held)
opens = []
for l in open(E + 'B/autopsy.json'):
    m = re.match(r'\s+(wires|via|free|walled)\s+(\S+)\s+([\d.]+) mm\s+at \[([\d.]+), ([\d.]+)\]', l)
    if m: opens.append((m.group(1), m.group(2)))
A = pcbnew.LoadBoard(E + 'A/routed.kicad_pcb')
B = pcbnew.LoadBoard(E + 'B/routed.kicad_pcb')


def items(b, net):
    s = []
    for t in b.GetTracks():
        if t.GetNetname() != net: continue
        if t.GetClass() == 'PCB_VIA':
            s.append(('v', (mm(t.GetX()), mm(t.GetY())), None, b.GetLayerName(0)))
        else:
            s.append(('w', (mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y)), b.GetLayerName(t.GetLayer())))
    return s


def sd(p, a, c):
    dx, dy = c[0]-a[0], c[1]-a[1]; L = dx*dx+dy*dy
    t = 0 if L == 0 else max(0, min(1, ((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L))
    return math.hypot(p[0]-a[0]-t*dx, p[1]-a[1]-t*dy)


def near(pathitems, other, rad=0.5):
    """min dist from any sampled point of path (A's wire/vias) to other item; layer-aware for wires"""
    pts = []
    for k, a, c, ly in pathitems:
        if k == 'v': pts.append((a, None))
        else:
            n = max(1, int(math.hypot(c[0]-a[0], c[1]-a[1]) / 0.25))
            for i in range(n+1):
                pts.append(((a[0]+(c[0]-a[0])*i/n, a[1]+(c[1]-a[1])*i/n), ly))
    best = 9
    for p, ly in pts:
        k, a, c, oly = other
        if k == 'v': d = math.hypot(p[0]-a[0], p[1]-a[1])
        else:
            if ly is not None and ly != oly: continue
            d = sd(p, a, c)
        best = min(best, d)
    return best


tabA = []
cnt = {'VIA-IN-PAD': 0, 'RUN': 0, 'OTHER': 0}
for cls, net in opens:
    path = items(A, net)
    vias_p = [i for i in path if i[0] == 'v']
    hv = []; hr = []
    for hn in held:
        for it in items(B, hn):
            d = near(path, it)
            if d < 0.5 + 0.3:  # 0.5 mm free zone + track half width margin
                (hv if it[0] == 'v' else hr).append((hn[4:-7], round(d, 2)))
    if hv: c = 'VIA-IN-PAD'
    elif hr: c = 'RUN'
    else: c = 'OTHER'
    # B's own wires of this net: did it route partially / on what layer
    cnt[c] += 1
    tabA.append({'net': net, 'cls': cls, 'A_vias': len(vias_p), 'A_layers': sorted({i[3] for i in path if i[0] == 'w'}),
                 'held_vias_near': sorted(set(hv))[:4], 'held_B_runs_near': sorted(set(hr))[:4], 'call': c})

# table B: designer
D = pcbnew.LoadBoard('runs/fixtures/kitspace_120-channel-test-board/raw.kicad_pcb')
cols = (65.175, 84.225, 90.575, 96.925)
rowsB = []
for net in sorted(D.GetNetsByName().keys() if False else {t.GetNetname() for t in D.GetTracks()} | {p.GetNetname() for p in D.GetPads()}):
    if not re.match(r'Net-\(C\d+-Pad1\)$', net): continue
    pads = [p for p in D.GetPads() if p.GetNetname() == net]
    if len(pads) < 2: continue
    pp = sorted((mm(p.GetPosition().x), mm(p.GetPosition().y)) for p in pads)
    if not any(abs(p[0]-c) < 0.3 for p in pp for c in cols): continue
    lay = {}; vias = []
    for t in D.GetTracks():
        if t.GetNetname() != net: continue
        if t.GetClass() == 'PCB_VIA': vias.append((mm(t.GetX()), mm(t.GetY())))
        else:
            k = D.GetLayerName(t.GetLayer()); lay[k] = round(lay.get(k, 0) + t.GetLength()/1e6, 1)
    spots = []
    for v in vias:
        dd = [math.hypot(v[0]-p[0], v[1]-p[1]) for p in pp]
        i = dd.index(min(dd)); p = pp[i]
        spots.append(('pad' if dd[i] < 0.3 else 'beside', round(v[0]-p[0], 2), round(v[1]-p[1], 2), 'end' + str(i)))
    rowsB.append({'net': net, 'pads': pp[:3], 'len': round(math.hypot(pp[0][0]-pp[-1][0], pp[0][1]-pp[-1][1]), 1),
                  'layers_mm': lay, 'nvias': len(vias), 'spots': spots, 'held_in_E497': net in heldset})
json.dump({'A': tabA, 'counts': cnt, 'B': rowsB}, open('runs/builder/e498/s1.json', 'w'), indent=1)
print(len(opens), cnt, len(rowsB))
