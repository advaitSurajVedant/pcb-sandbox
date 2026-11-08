import json
lay = json.load(open('runs/builder/e460/lay.json'))
G = lay['groups']
tot = 0
for gi, g in enumerate(G):
    if g.get('laid'):
        continue
    r = g.get('r460') or {}
    print('g%d %s w=%d run=%s ends=%s why=%s search=%s dbg=%s pads=%s stops=%s' % (
        gi, g.get('parts'), g['wires'], g.get('run_mm'), [round(x) for x in g['ends']], g.get('why'), r.get('search'), r.get('dbg'), r.get('pads'),
        [(s.get('kind'), round(s.get('depth', -1), 2), round(s.get('dist', -1), 1)) for s in r.get('stops', [])][:3]))
