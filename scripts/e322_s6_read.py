import json
for a in "TC":
    d=json.load(open(f'runs/builder/e322/{a}/autopsy.json'))
    print(a, json.dumps(d)[:900])
    l=json.load(open(f'runs/builder/e322/{a}/log.json'))
    print(a,'log keys',list(l)[:25])
