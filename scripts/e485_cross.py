"""E485 s2 crossers (informational): nets of the A board (E477 arm A, v64 final) whose wires come within lane reach of the new corridor, per layer."""
import json, sys, math, pathlib, importlib.util
R = pathlib.Path(__file__).resolve().parent.parent
sp = importlib.util.spec_from_file_location('autopsy', R / 'tools/autopsy.py'); ap = importlib.util.module_from_spec(sp)
sys.modules['autopsy'] = ap; sp.loader.exec_module(ap)
cen = json.load(open(R / 'runs/builder/e485/s2_corr.json'))['F.Cu']['cen']
fin = ap.parse_board(R / 'runs/builder/e477/s4/work/A-aleste/routed.kicad_pcb')
KK = ('/Clocks & CRTC/KK0', '/Clocks & CRTC/KK1', '/Clocks & CRTC/KK2')
def psd(p, a, c):
    dx, dy = c[0] - a[0], c[1] - a[1]; L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)
def near(a, c):  # min distance between segment a-c and the centreline (sampled)
    best = 1e9
    for k in range(9):
        q = (a[0] + (c[0] - a[0]) * k / 8, a[1] + (c[1] - a[1]) * k / 8)
        best = min(best, min(psd(q, u, v) for u, v in zip(cen, cen[1:])))
    return best
reach = 0.9 + 0.2 + 0.2 + 0.2 + 0.2
on = {0: set(), 1: set()}
for tr in fin['tracks']:
    n = fin['nets'][tr[6]]
    if not n or n in KK: continue
    if near((tr[0], tr[1]), (tr[2], tr[3])) <= reach: on[0 if tr[5] == 0 else 1].add(n)
F, B = on[0], on[1]
out = {'cross_on_F': len(F), 'cross_on_B': len(B), 'F_only': len(F - B), 'B_only': len(B - F), 'both': len(F & B),
       'bus_on_F: crossers only on B (already on the other layer, free)': len(B - F), 'bus_on_F: crossers on F (must change layer)': len(F),
       'bus_on_B: crossers only on F (free)': len(F - B), 'bus_on_B: crossers on B (must change layer)': len(B)}
json.dump(out, open(R / 'runs/builder/e485/s2_cross.json', 'w'), indent=1)
print(json.dumps(out))
