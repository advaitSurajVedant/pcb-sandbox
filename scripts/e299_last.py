import json, subprocess, collections, os, tempfile
d=json.load(open('runs/builder/e299/karabas/split2.json'))
for o in d['other']:
    if o[2].startswith('a'): print(o)
out=tempfile.mkdtemp()+'/s.json'
subprocess.run(['tools/kicad-cli','pcb','drc','--format','json','-o',out,'runs/builder/e299b/srambo/routed.kicad_pcb'],capture_output=True)
r=json.load(open(out))
print(len(r['violations']),len(r['unconnected_items']))
print(collections.Counter(v['type'] for v in r['violations']))
for u in r['unconnected_items'][:3]:print([i['description'] for i in u['items']])
