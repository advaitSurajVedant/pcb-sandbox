"""Toy DSN: 3-net bus on F.Cu + 1 crosser. Arms chopped / long / none. usage: e495_toy.py <outdir>"""
import sys, math, os
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
U = 1000.0  # um per mm
bus_y = [20.0, 21.6, 23.2]

def path(y):
    return [(1, y), (10, y), (12, y + 0.5), (30, y + 0.5), (32, y), (41, y)]

def chop(pts, n_total=150):
    L = sum(math.hypot(b[0]-a[0], b[1]-a[1]) for a, b in zip(pts, pts[1:]))
    segs = []
    for a, b in zip(pts, pts[1:]):
        l = math.hypot(b[0]-a[0], b[1]-a[1]); k = max(1, round(n_total * l / L))
        for i in range(k):
            segs.append(((a[0]+(b[0]-a[0])*i/k, a[1]+(b[1]-a[1])*i/k),
                         (a[0]+(b[0]-a[0])*(i+1)/k, a[1]+(b[1]-a[1])*(i+1)/k)))
    return segs

def hdr():
    pads = []
    for i, y in enumerate(bus_y):
        pads += [(f'A{i}', 1, y, f'BUS{i}'), (f'B{i}', 41, y, f'BUS{i}')]
    if len(sys.argv) < 3 or sys.argv[2] == 'nowall':
        pads += [('XA', 21, 14, 'CROSS'), ('XB', 21, 30, 'CROSS')]
    s = ['(pcb toy', ' (parser', '  (string_quote ")', '  (space_in_quoted_tokens on)', '  (host_cad "KiCad\'s Pcbnew")', '  (host_version "9.0.8+1")', ' )',
         ' (resolution um 10)', ' (unit um)', ' (structure',
         '  (layer F.Cu (type signal) (property (index 0)))', '  (layer B.Cu (type signal) (property (index 1)))',
         '  (boundary (path pcb 0  0 0  42000 0  42000 -40000  0 -40000  0 0))',
         '  (via "Via[0-1]_1000:500_um")', *([] if 'nowall' in sys.argv else ['  (keepout "" (polygon B.Cu 0 0 -17000 42000 -17000 42000 -27000 0 -27000))']), '  (rule (width 400) (clearance 200) (clearance 150 (type smd_smd)))', ' )',
         ' (placement', '  (component PADIMG']
    for r, x, y, n in pads:
        s.append(f'   (place {r} {x*U:.0f} {-y*U:.0f} front 0 (PN P))')
    s += ['  )', ' )', ' (library', '  (image PADIMG (pin Round[A]Pad_800_um 1 0 0))',
          '  (padstack Round[A]Pad_800_um (shape (circle F.Cu 800)) (shape (circle B.Cu 800)) (attach off))',
          '  (padstack "Via[0-1]_1000:500_um" (shape (circle F.Cu 1000)) (shape (circle B.Cu 1000)) (attach off))', ' )', ' (network']
    nets = {}
    for r, x, y, n in pads:
        nets.setdefault(n, []).append(r + '-1')
    for n, p in nets.items():
        s.append(f'  (net {n} (pins {" ".join(p)}))')
    s += ['  (class kicad_default ' + ' '.join(nets) + ' (circuit (use_via "Via[0-1]_1000:500_um")) (rule (width 400) (clearance 200)))', ' )', ' (wiring']
    return s

def c(p):
    return f'{p[0]*U:.0f} {-p[1]*U:.0f}'

for arm in ('chopped', 'long', 'none'):
    s = hdr()
    for i, y in enumerate(bus_y):
        pts = path(y)
        if arm == 'long':
            s.append(f'  (wire (path F.Cu 400  {"  ".join(c(p) for p in pts)})(net BUS{i}))')
        elif arm == 'chopped':
            for a, b in chop(pts):
                s.append(f'  (wire (path F.Cu 400  {c(a)}  {c(b)})(net BUS{i}))')
    s += [' )', ')']
    open(f'{out}/{arm}.dsn', 'w').write('\n'.join(s) + '\n')
print('ok', len(chop(path(20))))
