"""E366: bundle wire pairs that were side by side in the plain lay (SW1T) but not in the reserved-lane lay (RESF):
mm lost per class of what happened to the RESF wires. No reservation is logged per leg: 'off lane' is a proxy."""
import json, sys, math, importlib.util
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('autopsy', ROOT / 'tools/autopsy.py')
a = importlib.util.module_from_spec(spec); sys.modules['autopsy'] = a; spec.loader.exec_module(a)
S = ROOT / 'runs/builder/e360/lay/work'; R = ROOT / 'runs/builder/e364/job34_resf/work'
CL = ['failed', 'other_layer', 'detour_off_lane', 'lane_shift_sibling_moved']


def length(segs): return sum(math.hypot(s[2] - s[0], s[3] - s[1]) for s in segs or [])


def layers(segs):
    d = {}
    for s in segs or []:
        d[s[5]] = d.get(s[5], 0) + math.hypot(s[2] - s[0], s[3] - s[1])
    return d


def main():
    tot = dict.fromkeys(CL, 0.0); per = {}; dropped = []; lostall = 0.0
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
        dsum = sum(a._side_by_side(db.get(b['nets'][i]), db.get(b['nets'][i + 1]), pitch=min(b['pitch_a'], b['pitch_b']))
                   for b in bl for i in range(len(b['nets']) - 1))
        if dsum <= 0:
            dropped.append(n); continue
        failed = set()
        p = wd / 'RESF/legs348.jsonl'
        if p.exists():
            for l in p.read_text().splitlines():
                for g in json.loads(l).get('legs', []):
                    if not g['ok']: failed.add(g['net'])
        c = dict.fromkeys(CL, 0.0)
        for b in bl:
            pp = min(b['pitch_a'], b['pitch_b']); N = b['nets']
            for i in range(len(N) - 1):
                x, y = N[i], N[i + 1]
                ms = a._side_by_side(sb.get(x), sb.get(y), pitch=pp)
                mr = a._side_by_side(rb.get(x), rb.get(y), pitch=pp)
                dm = a._side_by_side(db.get(x), db.get(y), pitch=pp)
                lost = max(0.0, min(ms, dm) - min(mr, dm))
                if lost <= 0: continue
                if x in failed or y in failed or not rb.get(x) or not rb.get(y): k = 'failed'
                else:
                    lx, ly = layers(rb[x]), layers(rb[y])
                    if max(lx, key=lx.get) != max(ly, key=ly.get): k = 'other_layer'
                    elif max(length(rb[x]) / max(length(db.get(x)), 1), length(rb[y]) / max(length(db.get(y)), 1)) > 1.3: k = 'detour_off_lane'
                    else: k = 'lane_shift_sibling_moved'
                c[k] += lost
        per[n] = c
        for k in CL: tot[k] += c[k]
    top = sorted(per, key=lambda n: -sum(per[n].values()))[:3]
    out = [f"pairs adjacent (sbs) in SW1T lost in RESF, mm by RESF class; boards {len(per)}, dropped designer_mm<=0: {len(dropped)} {dropped[:4]}",
           "class proxy (no per-leg reservation logged): failed=net has failed leg/no copper; other_layer=main layers differ; detour_off_lane=laid>1.3x designer length; else lane_shift_sibling_moved"]
    for n in top: out.append(f"top {n[:34]}: " + ' '.join(f"{k}={per[n][k]:.0f}" for k in CL))
    T = sum(tot.values())
    out.append("POOLED " + ' '.join(f"{k}={tot[k]:.0f} ({100*tot[k]/max(T,1):.0f}%)" for k in CL) + f" total={T:.0f}mm")
    (ROOT / 'runs/builder/e366/pairs.txt').write_text('\n'.join(out) + '\n')
    print('\n'.join(out))


main()
