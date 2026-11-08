import json
t = json.load(open('runs/builder/e460/table.json'))
lay = json.load(open('runs/builder/e460/lay.json'))
G = lay['groups']
A = json.load(open('runs/autopsy/fr-keepout@v64-e14-c3/dev-v2-rs2/pcbench__Aleste-520EX_aleste.json'))
rep = {(r['a'], r['b']): r for r in A['via_plan']['bundle_report']['list']}
for x in t:
    ns = set(rep[(x['a'], x['b'])]['nets'])
    print('BUNDLE', x['a'], x['b'], x['wires'], 'des', x['designer'], 'ours', x['ours'])
    for gi, g in enumerate(G):
        ov = len(ns & set(g['uw_nets']))
        if ov:
            print('   g%d ov=%d/%d parts=%s laid=%s why=%s run=%s len=%s start=%s direct=%s' % (gi, ov, len(ns), g['parts'], g['laid'], g.get('why'), g.get('run_mm'), g.get('length_mm'), g.get('start_mm'), g.get('direct')))
