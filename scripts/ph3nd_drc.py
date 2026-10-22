import json
R = 'runs/eval/joint-search-v5-place-v2-rs2-e10-pin34-r1/place-v2-rs2/'
for b in ['iCE40-IO_ICE40-IO_Rev_A', 'VariableGainAmplifier_AnalogFrontEnd']:
    d = json.load(open(R + b + '/routed_drc.json'))
    print(b, len(d['unconnected_items']), len(d['violations']), sorted({v['type'] for v in d['violations']}))
    for u in d['unconnected_items'][:3]:
        print([i['description'] for i in u['items']])
