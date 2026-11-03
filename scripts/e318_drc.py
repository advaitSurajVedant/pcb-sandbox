import json, collections, subprocess
subprocess.run(['tools/kicad-cli', 'pcb', 'drc', '--severity-error', '--format', 'json', '-o', 'runs/builder/e318/drc.json',
                'runs/builder/e318/lanes_input.kicad_pcb'], capture_output=True)
d = json.load(open('runs/builder/e318/drc.json'))
v = d.get('violations', [])
print(dict(collections.Counter(x['type'] for x in v)))
# baseline: the starter board's own errors
subprocess.run(['tools/kicad-cli', 'pcb', 'drc', '--severity-error', '--format', 'json', '-o', 'runs/builder/e318/drc_base.json',
                'runs/builder/e318/L/input.kicad_pcb'], capture_output=True)
b = json.load(open('runs/builder/e318/drc_base.json')).get('violations', [])
print('base', dict(collections.Counter(x['type'] for x in b)))
key = lambda x: (x['type'], tuple(sorted(i['description'] for i in x['items'])))
bs = {key(x) for x in b}
new = [x for x in v if key(x) not in bs]
print('new', dict(collections.Counter(x['type'] for x in new)))
for x in new[:5]:
    print(x['type'], [i['description'][:80] for i in x['items']])
