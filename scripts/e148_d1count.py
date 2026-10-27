import subprocess, json, collections, sys
d = sys.argv[1] if len(sys.argv) > 1 else 'runs/builder/e148/d1'
out = {}
for f in ('e136-work/plan', 'fr-work/board'):
    o = f'{d}/{f.split("/")[1]}_drc.json'
    subprocess.run(['/home/advait/pcb-sandbox/tools/kicad-cli', 'pcb', 'drc', '--format', 'json', '--severity-error', '-o', o, f'{d}/{f}.kicad_pcb'], capture_output=True)
    v = json.load(open(o))['violations']
    out[f] = dict(collections.Counter(x['type'] for x in v))
    out[f + '_segs'] = open(f'{d}/{f}.kicad_pcb').read().count('(segment')
print(json.dumps(out))
