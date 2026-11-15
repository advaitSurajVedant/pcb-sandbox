import json
d=json.load(open('data/neck_walled_pins.json'))
for k,v in d.items():
    print(k, v if k.startswith('_') else {a:b for a,b in v.items()})
for f in ['pwm_necks','pwm_v69']:
    d=json.load(open(f'runs/builder/e528/{f}.json'))
    print(f,d['source'])
    for v in d['violations']:
        if 'clear' in v['type'] or v['type']=='shorting_items':
            print(v['type'],v['description'][:110],[(i['description'][:70],i['pos']) for i in v['items']])
