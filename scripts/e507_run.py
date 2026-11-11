import json, glob, subprocess, os
R = 'runs/autopsy/%s/dev-v2-rs2/'
E = 'block-one-layer@v1-e14-c1'
V = 'fr-keepout@v63-e14-c3'
os.makedirs('runs/builder/e507', exist_ok=True)
out = {}
for f in sorted(glob.glob('data/blocks/*.json')):
    d = json.load(open(f))
    b = d['input'].split('/')[-3]
    intra = set(d['intra'])
    btw = set(d['between'])
    row = {}
    for tag, run in (('e450', E), ('v63', V)):
        a = json.load(open(R % run + b + '.json'))
        j = 'runs/builder/e507/%s_%s.json' % (tag, b)
        subprocess.run(['uv', 'run', 'python', 'tools/autopsy.py', 'bundles', a['input'], '--routed', a['routed'],
                        '--designer', a['designer'], '--json', j], capture_output=True)
        bj = json.load(open(j)) if os.path.exists(j) else {}
        cl = {}
        for o in a['list']:
            if o['class'] not in ('via', 'wires'):
                continue
            n = o['net']
            k = 'intra' if n in intra else ('inter' if n in btw else 'none')
            cl.setdefault(o['class'], {}).setdefault(k, 0)
            cl[o['class']][k] += 1
        row[tag] = dict(opens=a['opens'], classes=a['classes'], split=cl,
                        bundle={k: v for k, v in bj.items() if not isinstance(v, (list, dict))},
                        keys=list(bj))
    out[b] = row
json.dump(out, open('runs/builder/e507/all.json', 'w'), indent=1)
for b, r in out.items():
    print(b[8:30], r['e450']['opens'], r['v63']['opens'], r['e450']['split'], r['v63']['split'])
print(out[b]['e450']['bundle'], out[b]['e450']['keys'])
