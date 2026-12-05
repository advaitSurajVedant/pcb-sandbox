import importlib.util, json, glob, sys
sys.path.insert(0, 'tools')
spec = importlib.util.spec_from_file_location('autopsy', 'tools/autopsy.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
raw = json.load(open('runs/builder/e566/raw.json'))
keys = {'P8000': 'P8000_WDC', 'Balthazar': 'Balthazar', 'poncho': 'poncho', 'nunchuk': 'nunchuk', 'pwm': 'pwm-2420'}
for b, runs in raw.items():
    for run, l in runs.items():
        if l is None:
            d = glob.glob('runs/eval/%s/dev-v2-rs2/*%s*/s0' % (run, keys[b]))[0]
            r = m.autopsy(d + '/routed.kicad_pcb', d + '/input.kicad_pcb')
            runs[run] = [[x['net'], x['a'], x['b'], x['class'], x['blockers']] for x in r['list']]
json.dump(raw, open('runs/builder/e566/raw.json', 'w'))
# distinct connections: key by net + rounded endpoints
rows = {}
for b, runs in raw.items():
    for run, l in runs.items():
        for net, a, c, cls, bl in l:
            k = (b, net, tuple(sorted([tuple(round(v, 1) for v in a), tuple(round(v, 1) for v in c)])))
            e = rows.setdefault(k, {'runs': [], 'cls': set(), 'bl': set()})
            e['runs'].append(run.split('@')[1][:3] + run[-2:])
            e['cls'].add(cls)
            e['bl'].update(x if isinstance(x, str) else json.dumps(x) for x in bl)
out = []
for k, e in rows.items():
    out.append({'board': k[0], 'net': k[1], 'ends': k[2], 'runs': e['runs'], 'cls': sorted(e['cls']), 'bl': sorted(e['bl'])})
json.dump(out, open('runs/builder/e566/rows.json', 'w'), indent=0)
print(len(out))
for o in out:
    print(o['board'], o['net'], len(o['runs']), o['cls'], len(o['bl']))
