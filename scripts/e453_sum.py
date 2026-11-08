import json
for t in ('base', 'e453'):
    d = json.load(open(f'runs/builder/e453/{t}.json'))
    s = d['summary']
    s.pop('e448', None)
    print(s)
    rows = [x for x in d['rows'] if 'viol' in x]
    print(' sample fail', [(x['viol'], x['rect_hits'], x['shape_hits']) for x in rows if x['viol']][:8])
