import json
l = json.load(open('runs/builder/e279/d/karabas/on/fr-work/lanes.json'))
print(len(l), {k: (v if k != 'pts' else len(v)) for k, v in l[0].items()})
