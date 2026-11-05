"""E368: bundle wire pairs that were side by side in the plain lay (SW1T) but not in the reserved-lane lay (RESF):
mm lost per class of what happened to the RESF wires. No reservation is logged per leg: 'off lane' is a proxy."""
import json, sys, math, importlib.util
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('autopsy', ROOT / 'tools/autopsy.py')
a = importlib.util.module_from_spec(spec); sys.modules['autopsy'] = a; spec.loader.exec_module(a)
S = ROOT / 'runs/builder/e360/lay/work'; R = ROOT / 'runs/builder/e364/job34_resf/work'
CL0 = ['failed', 'other_layer', 'detour_off_lane', 'lane_shift_sibling_moved']


def length(segs): return sum(math.hypot(s[2] - s[0], s[3] - s[1]) for s in segs or [])


def layers(segs):
    d = {}
    for s in segs or []:
        d[s[5]] = d.get(s[5], 0) + math.hypot(s[2] - s[0], s[3] - s[1])
    return d


def main():
    T = {'plain': 0.0, 'res': 0.0, 'pick': 0.0, 'des': 0.0}; per = {}; npick = nb = 0
    for wd in sorted(R.iterdir()):
        n = wd.name
        if not (wd / 'RESF/lay.kicad_pcb').exists() or not (S / n / 'SW1T/lay.kicad_pcb').exists():
            continue
        inp = str(wd / 'RESF/input.kicad_pcb')
        des = a._designer(ROOT, 'pcbench__' + n) or a._designer(ROOT, n)
        bi = a.parse_board(Path(inp)); seg_in = a.ratsnest(bi, max_pads=5000)
        bl = a.find_bundles(bi, inp, seg_in)
        db = a._segs_by_net(a.parse_board(des))
        sb = a._segs_by_net(a.parse_board(S / n / 'SW1T/lay.kicad_pcb'))
        rb = a._segs_by_net(a.parse_board(wd / 'RESF/lay.kicad_pcb'))
        c = {'plain': 0.0, 'res': 0.0, 'pick': 0.0, 'des': 0.0}
        for b in bl:
            pp = min(b['pitch_a'], b['pitch_b']); N = b['nets']; ms = mr = md = 0.0
            for i in range(len(N) - 1):
                x, y = N[i], N[i + 1]
                dm = a._side_by_side(db.get(x), db.get(y), pitch=pp)
                ms += min(a._side_by_side(sb.get(x), sb.get(y), pitch=pp), dm)
                mr += min(a._side_by_side(rb.get(x), rb.get(y), pitch=pp), dm)
                md += dm
            c['plain'] += ms; c['res'] += mr; c['des'] += md; c['pick'] += max(ms, mr)
            nb += 1; npick += mr > ms
        per[n] = c
        for k in T: T[k] += c[k]
    top = sorted(per, key=lambda n: -(per[n]['pick'] - max(per[n]['plain'], per[n]['res'])))[:3]
    d = max(T['des'], 1)
    out = [f"boards {len(per)}, bundles {nb}, designer sbs mm {T['des']:.0f}",
           f"share of designer sbs: plain={T['plain']/d:.3f} reserved={T['res']/d:.3f} pick={T['pick']/d:.3f}",
           f"bundles where reserved > plain: {npick}",
           f"GATE pick>=.225: {'PASS' if T['pick']/d >= .225 else 'FAIL'}"]
    for n in top: out.append(f"top gain {n[:34]}: plain={per[n]['plain']:.0f} res={per[n]['res']:.0f} pick={per[n]['pick']:.0f}")
    (ROOT / 'runs/builder/e368/pick.txt').write_text('\n'.join(out) + '\n')
    print('\n'.join(out))


main()
