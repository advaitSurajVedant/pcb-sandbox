import sys, json, glob, re
from collections import Counter
sys.path.insert(0, '.')
from eval import drc, metrics
from router.fr_keepout import legalize
R = 'runs/eval/fr-keepout@v67-e14-c1/dev-v2-rs2/'
for name in sys.argv[1:]:
    s0 = glob.glob(R + 'pcbench__%s_*/s0' % name)[0]
    raw = glob.glob('runs/fixtures/%s_%s/raw.kicad_pcb' % (name, name))
    print(name, raw)
    r = drc.run(raw[0], rules_from=s0 + '/fr-work/input.kicad_pcb', severity_overrides=metrics.POLICY, return_report=True)
    v = [x for x in r['report']['violations'] if x.get('type') in legalize.CONFLICT_TYPES and not drc._is_excluded(x) and 'zone' not in (x.get('description') or '')]
    c = Counter()
    for x in v:
        m = re.search(r"\((netclass '[^']*'|pad|[a-z ]*) ?clearance ([\d.]+)", x.get('description') or '')
        c[(x['type'], m.group(1) if m else '?', m.group(2) if m else '?')] += 1
    print(' designer conflict violations', len(v), dict(c.most_common(6)))
