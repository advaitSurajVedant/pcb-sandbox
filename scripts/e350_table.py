"""E348 step 1 -> runs/builder/e348/step1.txt. SP vs P2 side-by-side loss by class; S_nosearch split by the blocker of the net's first failed leg; DRC of 4 boards."""
import json, glob, collections, os, subprocess
import sys
ARM = sys.argv[1]
d = 'runs/builder/e346/'
rows = {a: {r['board']: r for r in map(json.loads, open(d + 'rows_%s.jsonl' % a)) if r.get('board')} for a in (ARM, 'P2')}


def lcls(rt):
    if rt['noMg']: return 'own_earlier_legs'
    if rt['noLaid']: return 'earlier_groups_copper'
    if rt['big']: return 'window_12mm'
    if rt['bare']: return 'both_copper'
    if rt.get('bareW'): return 'search_clearance_doubled'
    if rt['bare40']: return 'window+copper'
    return 'walled_pads_edge'


out = []
T = collections.defaultdict(float)
legc = collections.Counter(); legmm = collections.Counter(); thirds = collections.Counter()
out.append('board | des | SPkept | P2kept | gap | S_nosearch classes (mm of designer side-by-side lost)')
for n in sorted(rows[ARM]):
    r = rows[ARM][n]; q = rows['P2'].get(n)
    if not q:
        continue
    f = d + 'lay/work/%s/%s/legs348.jsonl' % (n, ARM)
    netcls = {}; netthird = {}
    if os.path.exists(f):
        for l in open(f):
            j = json.loads(l); npin = max(len(j['pins']), 1)
            for g in j['legs']:
                if g['ok']:
                    continue
                c = lcls(g['rt']); legc[c] += 1; legmm[c] += g['mm']
                if g['net'] not in netcls:
                    netcls[g['net']] = c; netthird[g['net']] = min(2, 3 * g['k'] // npin)
    cl = collections.Counter()
    for key, v in r.get('sa_net', {}).items():
        net, step = key.rsplit('|', 1)
        if step == 'S_nosearch':
            c = netcls.get(net, 'unlogged'); cl['S:' + c] += v; thirds[netthird.get(net, 3)] += v
        else:
            cl[step] += v
    pc = collections.Counter()
    for key, v in q.get('sa_net', {}).items():
        pc[key.rsplit('|', 1)[1]] += v
    for k, v in r.get('sf', {}).items(): cl['f:' + k] += v
    for k, v in q.get('sf', {}).items(): pc['f:' + k] += v
    gap = q['kept'] - r['kept']
    for k, v in cl.items(): T['SP ' + k] += v
    for k, v in pc.items(): T['P2 ' + k] += v
    T['des'] += r['des']; T['SPkept'] += r['kept']; T['P2kept'] += q['kept']; T['gap'] += gap
    out.append('%-34s %6.0f %6.0f %6.0f %6.0f | %s' % (n[:34], r['des'], r['kept'], q['kept'], gap, {k[2:]: round(v) for k, v in cl.items() if k.startswith('S:')}))
out.append('POOLED des %.0f SP kept %.0f (%.3f) P2 kept %.0f (%.3f) gap %.0f mm' % (T['des'], T['SPkept'], T['SPkept'] / T['des'], T['P2kept'], T['P2kept'] / T['des'], T['gap']))
cls = sorted({k[3:] for k in T if k[:3] in ('SP ', 'P2 ')})
tot = 0
out.append('class | SP loss | P2 loss | SP-P2')
for c in cls:
    dl = T['SP ' + c] - T['P2 ' + c]; tot += dl
    out.append('%-32s %7.0f %7.0f %+8.0f' % (c, T['SP ' + c], T['P2 ' + c], dl))
out.append('classes sum %.0f vs gap %.0f (%.1f%% off)' % (tot, T['gap'], 100 * abs(tot - T['gap']) / T['gap']))
out.append('failed legs by blocker (count, leg mm): ' + json.dumps({k: [legc[k], round(legmm[k])] for k in legc}))
out.append('S_nosearch mm by third of lay order inside its group (0 first, 2 last, 3 unlogged): ' + json.dumps({str(k): round(v) for k, v in thirds.items()}))
tmp = os.environ.get('TMPDIR', '/tmp')
for key in ('Aleste', 'karabas-nano', 'Control_20Board', 'srambo_1_'):
    for b in glob.glob(d + 'lay/work/*' + key + '*'):
        js = tmp + '/drc348.json'
        subprocess.run(['tools/kicad-cli', 'pcb', 'drc', '--format', 'json', '--severity-error', '-o', js, b + '/' + ARM + '/lay.kicad_pcb'], capture_output=True, timeout=300)
        try:
            V = [x for x in json.load(open(js))['violations'] if x['type'] == 'clearance']
        except Exception:
            out.append('DRC ' + key + ' err'); continue
        kinds = collections.Counter()
        for x in V:
            kinds[' / '.join(sorted(i['description'].split(' [')[0].split(' on ')[0] for i in x['items']))] += 1
        out.append('DRC clearance %s: %d %s' % (os.path.basename(b)[:30], len(V), dict(kinds)))
os.makedirs('runs/builder/e350', exist_ok=True)
open('runs/builder/e350/table_%s.txt' % ARM, 'w').write('\n'.join(out) + '\n')
print('\n'.join(out[-22:]))
