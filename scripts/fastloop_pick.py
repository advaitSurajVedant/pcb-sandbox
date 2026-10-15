import json
rk = json.load(open('runs/builder/pcb-eun4/ranking.json'))[:10]
rows = json.load(open('runs/eval/fr-keepout@v23-e7/dev-v2/summary.json'))['rows']
by = {}
for r in rows:
    by.setdefault(r['board'], r['tiers'])
def line(b, t):
    return (b[9:42], t['T2_legal_completion'], t['T3_drc_errors'], t['T1_shorts'], t['T5_runtime_s'],
            t['detail'].get('unconnected_legal'))
top = {t['board']: t['pads'] for t in rk}
print('TOP10')
for b in top:
    print(line(b, by[b]), top[b])
print('CLEAN')
for b, t in sorted(by.items()):
    if t.get('clean_pass'):
        print(line(b, t))
