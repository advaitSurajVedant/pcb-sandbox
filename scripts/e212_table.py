"""E212 step 3: table of the 8 runs -> runs/builder/e212/use/table.md"""
import json, re
U = 'runs/builder/e212/use/'
L = []
for w in 'kp':
    for a in range(4):
        t = '%s_arm%d' % (w, a)
        try:
            run = json.loads(open(U + t + '.run.txt').read().split('\n')[0])
            au = json.loads(open(U + t + '.autopsy.txt').read().split('\n}')[0] + '\n}')
            bu = open(U + t + '.bundles.txt').read()
            m = re.search(r'kept ([\d.]+) \(score ([\d.]+)\)', bu)
            rows = re.findall(r'ours [\d.]+ mm, (\d+) vias \((\d+) in rows\)', bu)
            vias = sum(int(x[0]) for x in rows)
            inr = sum(int(x[1]) for x in rows)
            drc = [l for l in open(U + t + '.drc.txt').read().split('\n') if l.startswith('new')]
            L.append('| %s | arm %d | %d/%d | wires %s, via %s, free %s | %s | %d of %d | %s |' % (
                'karabas' if w == 'k' else 'P8000', a, run['wires_laid'], run['wires_planned'], au['classes']['wires'],
                au['classes']['via'], au['classes']['free'], m.group(2) if m else 'n/a', inr, vias, drc[0] if drc else '?'))
        except Exception as e:
            L.append('| %s | arm %d | missing: %s |' % (w, a, e))
h = '| board | arm | laid/planned | opens by cause | bundle score | vias in rows of ours | new DRC |\n|---|---|---|---|---|---|---|\n'
open(U + 'table.md', 'w').write(h + '\n'.join(L) + '\n')
print(h + '\n'.join(L))
