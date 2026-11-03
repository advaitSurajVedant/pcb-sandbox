import json, collections
d = json.load(open('runs/builder/e318/L/lay.out'))
json.dump(d, open('runs/builder/e318/lanes.json', 'w'))
g = d['groups']
why = collections.Counter(x.get('why', 'laid') for x in g)
rows = d['rows']
print('wires laid', d['wires'], 'groups laid', d['laid'], 'of', len(g), dict(why))
print('rows ok', sum(r['ok'] for r in rows), 'of', len(rows), [r['info'].get('why', 'ok')[:40] for r in rows])
with open('runs/builder/e318/table.md', 'w') as f:
    f.write('| group | parts | wires | run_mm | laid | why/len | direct |\n|-|-|-|-|-|-|-|\n')
    for i, x in enumerate(g):
        f.write('| %d | %s | %s | %s | %s | %s | %s |\n' % (i, '-'.join(x.get('parts', [x.get('part', '')])), x['wires'], x.get('run_mm', ''), x.get('laid'), x.get('why', x.get('length_mm')), x.get('direct', '')))
    f.write('\nrows:\n' + json.dumps(rows) + '\n')
