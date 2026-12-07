import sys, json
sys.path.insert(0, '.')
from router.place import pcb_ops
S = 'runs/eval/joint-search-v10-place-v2-rs2-e14-pin74-r1/place-v2-rs2/kitspace_120-channel-test-board/place/'
d = pcb_ops.dump(S + 'input.kicad_pcb', S + 'fixed.json')
size = {}
for p in d['parts']:
    pads = p['pads'] if not p['free'] else p['var'][0]['pads']
    for n, _, _ in pads:
        size[n] = size.get(n, 0) + 1
rows = []
for p in d['parts']:
    pads = p['pads'] if not p['free'] else p['var'][0]['pads']
    rows.append((sum(1 for n, _, _ in pads if 2 <= size[n] <= 40), len(pads), p['free'], p['ref']))
rows.sort(reverse=True)
print(len(rows), rows[:12])
rows2 = sorted(((len(p['pads'] if not p['free'] else p['var'][0]['pads']), p['free'], p['ref']) for p in d['parts']), reverse=True)
print(rows2[:8])
big = [r for r in rows2 if r[0] > 8][:3]
for _, _, ref in big:
    p = next(q for q in d['parts'] if q['ref'] == ref)
    pads = p['pads'] if not p['free'] else p['var'][0]['pads']
    print(ref, [(n, size[n]) for n, _, _ in pads][:20])
