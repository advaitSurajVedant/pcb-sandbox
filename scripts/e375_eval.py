"""E375: plan-only after-lay side-by-side per plan set (old data/trunks, new lay, union: old wins per net, new fills nets with no old wire)."""
import json, sys, math, importlib.util
from pathlib import Path
R = Path('.').resolve()
spec = importlib.util.spec_from_file_location('autopsy', R / 'tools/autopsy.py')
a = importlib.util.module_from_spec(spec); sys.modules['autopsy'] = a; spec.loader.exec_module(a)
RUN = R / 'runs/eval/fr-keepout@v61-e14-c2/dev-v2-rs2'
B = {'aleste': ('pcbench__Aleste-520EX_aleste', '1efb10c525127ea8'), 'karabas': ('pcbench__karabas-nano_karabas-nano-revB', 'c82febb9497cd46e')}


def by_net(d):
    o = {}
    for s in d['segments']:
        o.setdefault(s['net'], []).append((s['a'][0], s['a'][1], s['b'][0], s['b'][1], s['w'], s['layer']))
    return o


res = {}
for short, (name, key) in B.items():
    sd = RUN / name / 's0'; inp = str(sd / 'input.kicad_pcb'); des = a._designer(R, name)
    bi = a.parse_board(Path(inp)); bl = a.find_bundles(bi, inp, a.ratsnest(bi, max_pads=5000))
    db = a._segs_by_net(a.parse_board(des))
    old = by_net(json.load(open(R / 'data/trunks' / (key + '.json'))))
    new = by_net(json.load(open(R / 'runs/builder/e375/full' / short / 'kept.json')))
    union = dict(new); union.update(old)
    # new-only fill: nets old lacks
    sets = {'old': old, 'new': new, 'union': union}
    out = {}
    for sn, pb in sets.items():
        tot = 0.0; notr = 0.0; per = []
        for bi_, b in enumerate(bl):
            pp = min(b['pitch_a'], b['pitch_b']); N = b['nets']; m = 0.0; nt = 0.0
            for i in range(len(N) - 1):
                x, y = N[i], N[i + 1]
                dm = a._side_by_side(db.get(x), db.get(y), pitch=pp)
                mp = min(dm, a._side_by_side(pb.get(x), pb.get(y), pitch=pp))
                m += mp
            per.append(m)
            tot += m
        out[sn] = (round(tot, 1), per)
    # no-trunk bundles = those with 0 after-lay in old (table rows) and designer>0
    rows = [json.loads(l) for l in open(R / 'runs/builder/e373/table.jsonl') if name in l]
    nt = [r['bundle'] for r in rows if r['lost']['no-trunk'] > 0]
    res[short] = {'old_total': out['old'][0], 'new_total': out['new'][0], 'union_total': out['union'][0],
                  'notrunk_mm_designer_lost': round(sum(r['lost']['no-trunk'] for r in rows), 1),
                  'notrunk_after_old': round(sum(out['old'][1][i] for i in nt), 1),
                  'notrunk_after_new': round(sum(out['new'][1][i] for i in nt), 1),
                  'notrunk_after_union': round(sum(out['union'][1][i] for i in nt), 1),
                  'nets_old': len(old), 'nets_new': len(new), 'nets_union': len(union)}
print(json.dumps(res))
json.dump(res, open('runs/builder/e375/eval.json', 'w'), indent=1)
