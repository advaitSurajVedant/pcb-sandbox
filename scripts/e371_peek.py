import json,sys
b=sys.argv[1]
for v in range(8):
    d=json.load(open(f'runs/builder/e369/plain/work/{b}/BO8/lay.kicad_pcb.v{v}.json'))
    print(v,len(d['groups']),[(g.get('wires'),g.get('laid'),g.get('layer'),g.get('w_tot_mm'),len(g.get('uw_nets',[]))) if 'wires' in g else sorted(g)[:6] for g in d['groups']][:16])
