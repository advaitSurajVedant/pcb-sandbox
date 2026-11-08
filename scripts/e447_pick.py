import json
r = json.load(open('runs/builder/e447/rows.json'))['samples']
for b in ('Aleste', 'karabas-nano'):
    s = [x for x in r if x['board'] == b and x['cat'] == 'other_far']
    for x in s[::max(1, len(s) // 5)][:5]:
        print(json.dumps(x))
