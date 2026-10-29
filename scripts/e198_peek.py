import json
r = json.load(open('runs/builder/e197/stubs_raw.json'))
print(list(r), r['rules'])
print({k: (v if k != 'pads' else v[:1]) for k, v in r['rows'][0].items()})
a = json.load(open('runs/autopsy/fr-keepout@v40-e14-c1/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB.json'))
print(list(a))
print(a['list'][0])
vp = a.get('via_plan', {})
print({k: str(v)[:300] for k, v in vp.items()})
