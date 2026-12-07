import json,collections,sys,glob
base='/home/advait/pcb-sandbox/runs/e593/out/avr_frs_shield_avr_frs/'
for r in ['PIN-DES-ch0.7','PIN-DES-spread0','PIN-DES-state0','FREE-ch0.7']:
    d=json.load(open(base+r+'/routed_drc.json'))
    print('==',r,dict(collections.Counter(v['type'] for v in d['violations'])),len(d['unconnected_items']))
    for v in d['violations']:
        if v['type'] in('shorting_items','short'):
            print(v['description'],[(i['description'],i['pos']) for i in v['items']])
