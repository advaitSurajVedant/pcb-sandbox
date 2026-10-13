import json, collections
runs = ['joint-search-v2-place-v2-e7-r1', 'joint-search-v2-place-v2-e7-r2', 'joint-search-v2-place-v2-e7-r3',
        'placement-v4-place-v2-e7-r1']
out = {}
for board in ('NavigationThing_NavigationThing', 'clock_cb2'):
    for r in runs:
        p = 'runs/eval/%s/place-v2/%s/routed_drc.json' % (r, board)
        d = json.load(open(p))
        viol = d.get('violations', [])
        un = d.get('unconnected_items', [])
        types = collections.Counter(v.get('type') for v in viol)
        rec = {'types': dict(types), 'unconnected': len(un)}
        sh = [v for v in viol if v.get('type') == 'shorting_items']
        rec['shorts'] = [[(i.get('description', '')[:90]) for i in v.get('items', [])] + [v.get('description', '')[:100]]
                         for v in sh]
        out[board + '|' + r] = rec
        print(board[:10], r[-24:], rec['types'], 'unc', rec['unconnected'])
        for s in rec['shorts'][:3]:
            print('   ', str(s)[:420])
json.dump(out, open('runs/builder/pcb-uqzd/point1_3.json', 'w'), indent=1)
