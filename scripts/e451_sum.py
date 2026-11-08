import json, collections
d = json.load(open('runs/builder/e451/rows.json'))
c = collections.Counter(); own = collections.Counter()
for b in d['bends']:
    for k in ('in', 'out'):
        for p in b[k]:
            c[(k, p['cls'])] += 1
            own[(p['own'] == b['net'])] += 1
print('pad failures by seg/class', dict(c)); print('failing pad is own net', dict(own))
ds = [x for x in d['designer'] if x]
print('bends', len(d['bends']), 'with designer copper', len(ds), 'pass_rect', sum(x['pass_rect'] for x in ds), 'pass_shape', sum(x['pass_shape'] for x in ds))
sh = [b for b in d['bends'] if all(p['cls'] == 'shape' for k in ('in', 'out') for p in b[k]) and not b['why'].get('in:edge') and not b['why'].get('out:edge')]
print('bends whose every rect failure is shape-ok:', len(sh))
print('sample', d['bends'][0]['in'][:2], d['designer'][0])
