import sys, json, re, os
sys.path.insert(0, '/usr/lib/python3/dist-packages')
import pcbnew
R = 'runs/eval/'
E9 = R + 'joint-search-v5-place-v2-rs-e9-pin34-r1/place-v2-rs/'
E10 = R + 'joint-search-v5-place-v2-rs2-e10-pin34-r1/place-v2-rs2/'
BOARDS = {'avr_frs_shield': 'avr_frs_shield_avr_frs', 'iCE40-IO': 'iCE40-IO_ICE40-IO_Rev_A',
          'VariableGainAmplifier': 'VariableGainAmplifier_AnalogFrontEnd', 'bypass_crossmix': 'bypass_crossmix_bypass_crossmix'}


def bb(p):
    b = p.GetBoundingBox()
    return (b.GetLeft(), b.GetTop(), b.GetRight(), b.GetBottom())


def gap(a, b):
    dx = max(a[0] - b[2], b[0] - a[2], 0)
    dy = max(a[1] - b[3], b[1] - a[3], 0)
    return (dx * dx + dy * dy) ** .5 / 1e6


def pads(path):
    bd = pcbnew.LoadBoard(path)
    d = {}
    for f in bd.GetFootprints():
        for p in f.Pads():
            d[(f.GetReference(), p.GetNumber())] = p
    return bd, d


def free(p, allp):
    g = 99.
    for k, q in allp.items():
        if q is not p and q.GetNetname() != p.GetNetname() and q.GetNetname():
            g = min(g, gap(bb(p), bb(q)))
    return g


def widthfor(dru, net):
    w = 0.
    for m in re.finditer(r'\(rule "[^"]*" \(condition "([^"]*)"\) \(constraint track_width \(min ([0-9.]+)mm\)\)\)', dru):
        if "== '%s'" % net in m.group(1):
            w = float(m.group(2))
    return w


out = []
for name, d in BOARDS.items():
    dru = open(E10 + d + '/placed.kicad_dru').read()
    pro = json.load(open(E10 + d + '/placed.kicad_pro'))
    clr = pro.get('board', {}).get('design_settings', {}).get('rules', {}).get('min_clearance', 0.2)
    b9, p9 = pads(E9 + d + '/placed.kicad_pcb')
    b10, p10 = pads(E10 + d + '/placed.kicad_pcb')
    _, pd = pads('runs/fixtures/' + d + '/raw.kicad_pcb')
    moved = 0
    mx = 0.
    for f in b10.GetFootprints():
        g = b9.FindFootprintByReference(f.GetReference())
        if g is None:
            moved += 1
            continue
        dd = ((f.GetX() - g.GetX()) ** 2 + (f.GetY() - g.GetY()) ** 2) ** .5 / 1e6
        if dd > 0.001 or abs(f.GetOrientationDegrees() - g.GetOrientationDegrees()) > 0.01:
            moved += 1
            mx = max(mx, dd)
    out.append('## %s: footprints differing e9 vs e10 placement: %d (max shift %.2f mm); clearance %.2f' % (name, moved, mx, clr))
    drc = json.load(open(E10 + d + '/routed_drc.json'))
    for u in drc['unconnected_items']:
        row = []
        for it in u['items']:
            m = re.match(r'.*[Pp]ad (\S+) \[(.*)\] of (\S+)', it['description'])
            if not m:
                continue
            num, net, ref = m.groups()
            k = (ref, num)
            w = widthfor(dru, net)
            need = w + 2 * clr
            gp = free(p10[k], p10) if k in p10 else -1
            gd = free(pd[k], pd) if k in pd else -1
            row.append((ref, num, net, w, need, gp, gd))
        if not row:
            continue
        rs = any(r[5] < r[4] and r[6] >= r[4] for r in row)
        out.append('%s w=%.2f need=%.2f | %s | placed gap %s | designer gap %s | %s' % (
            row[0][2], row[0][3], row[0][4], '/'.join('%s.%s' % (r[0], r[1]) for r in row),
            '/'.join('%.2f' % r[5] for r in row), '/'.join('%.2f' % r[6] for r in row), 'ROOM-SHORT' if rs else 'ok'))
os.makedirs('runs/builder/pcb-h3nd', exist_ok=True)
open('runs/builder/pcb-h3nd/room.md', 'w').write('\n'.join(out) + '\n')
print(len(out))
