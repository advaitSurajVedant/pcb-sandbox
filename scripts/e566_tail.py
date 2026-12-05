import json, glob
boards = {'P8000': 'P8000_WDC', 'Balthazar': 'Balthazar', 'poncho': 'poncho', 'nunchuk': 'nunchuk', 'pwm': 'pwm-2420'}
out = {}
for v in (71, 72, 73):
    for s in ('t1', 't2', 't3', 'q1'):
        run = 'fr-keepout@v%d-e14-%s' % (v, s)
        for b, k in boards.items():
            a = glob.glob('runs/autopsy/%s/dev-v2-rs2/*%s*.json' % (run, k))
            r = glob.glob('runs/eval/%s/dev-v2-rs2/*%s*/s0/routed.kicad_pcb' % (run, k))
            if not r:
                continue
            if a:
                d = json.load(open(a[0]))
                l = [[x['net'], x['a'], x['b'], x['class'], x['blockers']] for x in d['list']]
            else:
                l = None
            out.setdefault(b, {})[run] = l
for b, runs in out.items():
    print(b, {r.split('@')[1]: (None if l is None else len(l)) for r, l in runs.items()})
json.dump(out, open('runs/builder/e566/raw.json', 'w'))
