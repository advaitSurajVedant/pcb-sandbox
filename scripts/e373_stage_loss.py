"""E373: where a v61 board loses the designer's side-by-side bus length, by stage.
After-lay = the stored trunk plan (data/trunks, what the lay hands to Freerouting); final = routed.kicad_pcb.
Per adjacent net pair of each designer bundle: lost = designer_sbs - min(final_sbs, designer_sbs), split:
  no-trunk   : designer minus plan, when a net of the pair has no plan wire (or the board has no plan)
  lay-failed : designer minus plan, when both nets are in the plan but the plan pair is short
  FR-ripped  : plan minus final, when a net's final copper is < 60% of its plan length
  FR-moved   : plan minus final otherwise (laid trunk moved apart)
"""
import argparse, json, math, sys, importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('autopsy', ROOT / 'tools/autopsy.py')
a = importlib.util.module_from_spec(spec); sys.modules['autopsy'] = a; spec.loader.exec_module(a)
RUN = ROOT / 'runs/eval/fr-keepout@v61-e14-c2/dev-v2-rs2'
BOARDS = ['pcbench__Aleste-520EX_aleste', 'pcbench__karabas-nano_karabas-nano-revB',
          'pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator', 'pcbench__kitspace_PSLab']
CL = ['no-trunk', 'lay-failed', 'FR-ripped', 'FR-moved']


def L(segs): return sum(math.hypot(s[2] - s[0], s[3] - s[1]) for s in segs or [])


def plan_for(name):
    for f in (ROOT / 'data/trunks').glob('*.json'):
        d = json.loads(f.read_text())
        if d.get('board', '').replace('pcbench__', '') == name.replace('pcbench__', ''):
            by = {}
            for s in d['segments']:
                by.setdefault(s['net'], []).append((s['a'][0], s['a'][1], s['b'][0], s['b'][1], s['w'], s['layer']))
            return by
    return {}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--out', default=str(ROOT / 'runs/builder/e373'))
    ap.add_argument('--boards', nargs='*', default=BOARDS)
    args = ap.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    rows = []; summ = {}
    for name in args.boards:
        sd = RUN / name / 's0'
        inp = str(sd / 'input.kicad_pcb'); des = a._designer(ROOT, name)
        bi = a.parse_board(Path(inp)); bl = a.find_bundles(bi, inp, a.ratsnest(bi, max_pads=5000))
        db = a._segs_by_net(a.parse_board(des)); fb = a._segs_by_net(a.parse_board(sd / 'routed.kicad_pcb'))
        pb = plan_for(name)
        tot = dict.fromkeys(CL, 0.0); dsum = fsum = 0.0
        for bi_, b in enumerate(bl):
            pp = min(b['pitch_a'], b['pitch_b']); N = b['nets']
            bt = dict.fromkeys(CL, 0.0); bd = bp = bf = 0.0
            for i in range(len(N) - 1):
                x, y = N[i], N[i + 1]
                dm = a._side_by_side(db.get(x), db.get(y), pitch=pp)
                mp = min(dm, a._side_by_side(pb.get(x), pb.get(y), pitch=pp))
                mf = min(dm, a._side_by_side(fb.get(x), fb.get(y), pitch=pp))
                bd += dm; bp += mp; bf += mf
                if dm - max(mp, mf) > 0:
                    bt['no-trunk' if (not pb.get(x) or not pb.get(y)) else 'lay-failed'] += dm - max(mp, mf)
                if mp - mf > 0:
                    rip = any(pb.get(n) and L(fb.get(n)) < 0.6 * L(pb[n]) for n in (x, y))
                    bt['FR-ripped' if rip else 'FR-moved'] += mp - mf
            for k in CL: tot[k] += bt[k]
            dsum += bd; fsum += bf
            rows.append({'board': name, 'bundle': bi_, 'nets': len(N), 'designer_mm': round(bd, 1), 'after_lay_mm': round(bp, 1),
                         'final_mm': round(bf, 1), 'lost': {k: round(v, 1) for k, v in bt.items()}, 'net_names': N[:6]})
        r = a.autopsy(sd / 'routed.kicad_pcb', inp, des)
        summ[name] = {'designer_mm': round(dsum, 1), 'final_mm': round(fsum, 1), 'gap': round(dsum - fsum, 1),
                      'classes': {k: round(v, 1) for k, v in tot.items()}, 'class_sum': round(sum(tot.values()), 1),
                      'open_classes': r['classes'], 'has_plan': bool(pb)}
        opens = {}
        for o in r['list']: opens.setdefault(o['net'], []).append(o['class'])
        summ[name]['_opens'] = opens
    # 10 worst bundles with their wires' autopsy causes
    worst = sorted(rows, key=lambda r: -sum(r['lost'].values()))[:10]
    for w in worst:
        op = summ[w['board']]['_opens']
        w['causes'] = {n: op[n] for n in w['net_names'] if n in op}
    pooled = {k: round(sum(s['classes'][k] for s in summ.values()), 1) for k in CL}
    for s in summ.values(): s.pop('_opens')
    res = {'per_board': summ, 'pooled': pooled, 'pooled_gap': round(sum(s['gap'] for s in summ.values()), 1),
           'pooled_class_sum': round(sum(pooled.values()), 1), 'worst10': worst}
    (out / 'table.jsonl').write_text('\n'.join(json.dumps(r) for r in rows) + '\n')
    (out / 'summary.json').write_text(json.dumps(res, indent=1))
    print(json.dumps({'pooled': pooled, 'gap': res['pooled_gap'], 'class_sum': res['pooled_class_sum'],
                      'per_board': {n[9:25]: {'gap': s['gap'], **s['classes']} for n, s in summ.items()}}))


main()
