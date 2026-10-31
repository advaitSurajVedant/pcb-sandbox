import sys, json
sys.path.insert(0, 'scripts')
import e255_split as e5
ap = e5.ap
d = 'runs/builder/e258/srambo_1_srambo_1/'
bf = ap.parse_board(d + 'final.kicad_pcb')
op = ap.ratsnest(bf, max_pads=5000)
pl = json.load(open(d + 'plan.json'))['plan']
mine = {n for p in pl for n in p['nets']}
print(len(op), str(op[0])[:200] if op else '')
names = []
for o in op:
    names.append(str(o)[:80])
print(names[:6])
x = e5.run('pcbench__srambo_1_srambo_1', rt_override=d + 'final.kicad_pcb')
print({k: (round(v, 1) if isinstance(v, float) else v) for k, v in x['rows'][11].items() if not isinstance(v, (list, dict))})
print({k: (round(v, 1) if isinstance(v, float) else v) for k, v in x['rows'][4].items() if not isinstance(v, (list, dict))})
print(pl[2]['nets'], pl[2]['LA'], pl[2]['LB'], pl[2]['W'])
print(sorted(mine))
