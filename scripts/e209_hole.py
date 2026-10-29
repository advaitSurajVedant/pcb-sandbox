import json
d = json.load(open('runs/builder/e209/p8k/drc.json'))
v = [x for x in d['violations'] if x['type'] == 'hole_clearance']
print(v[0]['description'])
for i in v[0]['items']:
    print(i['description'][:100])
print(len(v))
