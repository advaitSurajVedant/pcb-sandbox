import json
d = json.load(open('data/grouping/labels/pcbench__karabas-nano_karabas-nano-revB.json'))
b = d['bundles'][0]
print(list(b.keys()), len(d['bundles']))
print({k: (v if k != 'nets' else len(v)) for k, v in b.items()})
