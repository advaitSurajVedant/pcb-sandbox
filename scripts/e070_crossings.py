"""E070 step 1: bus crossings per place-v2 board, ours (bar run) vs designer reference. Informational."""
import json, sys, itertools, statistics, collections
import pcbnew
R = 'runs/eval/joint-search-v5-place-v2-rs2-e11-pin37-r1/place-v2-rs2/'
B = 'data/boards/placement/'
PW = ('GND', 'VCC', 'VDD', 'VSS', '+', 'VBUS', 'AGND', 'DGND', 'VEE')

def load(path):
    b = pcbnew.LoadBoard(path)
    pads = collections.defaultdict(lambda: collections.defaultdict(list))  # net -> ref -> [(x,y)]
    cen = {}
    for f in b.GetFootprints():
        ref = f.GetReference(); p = f.GetPosition(); cen[ref] = (p.x / 1e6, p.y / 1e6)
        for pd in f.Pads():
            n = pd.GetNetname()
            if not n or n.startswith('unconnected'): continue
            q = pd.GetPosition(); pads[n][ref].append((q.x / 1e6, q.y / 1e6))
    return pads, cen

def power(n):
    u = n.upper().lstrip('/')
    return any(u.startswith(k) or k in u and k not in ('+',) for k in PW[:5] + PW[5:]) or u.startswith('+') or u.startswith('-')

def buses(pads):
    pair = collections.defaultdict(list)
    for n, d in pads.items():
        if power(n) or len(d) != 2 or sum(len(v) for v in d.values()) > 4: continue
        a, b = sorted(d)
        pair[(a, b)].append(n)
    return {k: v for k, v in pair.items() if len(v) >= 3}

def cross(pads, cen, bus):
    tot = 0
    for (a, b), nets in bus.items():
        ax, ay = cen[a]; bx, by = cen[b]
        dx, dy = bx - ax, by - ay; L = (dx * dx + dy * dy) ** .5
        if L < 1e-6: continue
        nx, ny = -dy / L, dx / L
        pr = []
        for n in nets:
            pa = pads[n][a]; pb = pads[n][b]
            best = min(((p, q) for p in pa for q in pb), key=lambda t: (t[0][0]-t[1][0])**2 + (t[0][1]-t[1][1])**2)
            pr.append((best[0][0]*nx + best[0][1]*ny, best[1][0]*nx + best[1][1]*ny))
        for (a1, b1), (a2, b2) in itertools.combinations(pr, 2):
            if (a1 - a2) * (b1 - b2) < 0: tot += 1
    return tot

rows = [json.loads(l) for l in open(R + 'rows.jsonl')]
out = {}
for r in rows:
    bd = r['board']
    try:
        po, co = load(R + bd + '/place/placed.kicad_pcb')
        bus = buses(po)
        ours = cross(po, co, bus)
        des = None
        try:
            pr, cr = load(B + bd + '/reference.kicad_pcb')
            des = cross(pr, cr, bus)  # same bus list (by part/net names)
        except Exception as e:
            pass
        out[bd] = dict(clean=bool(r['tiers']['clean_pass']), buses=len(bus), ours=ours, designer=des,
                       pairs=sum(len(v) * (len(v) - 1) // 2 for v in bus.values()))
    except Exception as e:
        out[bd] = dict(error=str(e)[:80])
json.dump(out, open('runs/builder/e070/crossings.json', 'w'), indent=1)
ok = [v for v in out.values() if 'ours' in v]
unc = [(k, v) for k, v in out.items() if 'ours' in v and not v['clean']]
worse = [k for k, v in unc if v['designer'] is not None and v['ours'] > v['designer']]
cl = [v['ours'] / max(v['buses'], 1) for v in ok if v['clean'] and v['buses']]
print('boards', len(ok), 'with buses', sum(1 for v in ok if v['buses']), 'unclean', len(unc), 'unclean worse than designer', len(worse))
print('median ours/bus clean', round(statistics.median(cl), 2) if cl else None)
for k, v in sorted(out.items(), key=lambda t: (t[1].get('clean', 0), t[0])):
    if v.get('buses'): print(k[:28], 'C' if v['clean'] else 'u', v['buses'], v['ours'], v['designer'])
