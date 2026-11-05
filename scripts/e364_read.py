"""E364 step 1 table -> runs/builder/e364/step1.txt"""
import json, sys
from pathlib import Path
sys.path.insert(0, 'scripts')
from e352_table_cls import lcls
B = ['decelerator4030_decelerator4030', 'poncho_fpga_fpga-dongle']
out = ['board arm | legs ok | legs why=max_pops | own-bundle failed mm | other failed mm | max cap seen | (k=0 is RESF from E360 fix2)']
for b in B:
    for root, a in (('e360/fix2', 'RESF'), ('e364/k1000', 'RESF'), ('e364/k8000', 'RESF')):
        p = Path('runs/builder') / root / 'work' / b / a / 'legs348.jsonl'
        n = ok = mp = own = oth = cap = 0
        if p.exists():
            for l in p.read_text().splitlines():
                for g in json.loads(l).get('legs', []):
                    n += 1; ok += bool(g['ok'])
                    cap = max(cap, (g.get('pops') or [0])[0])
                    if not g['ok']:
                        mp += g.get('why') == 'max_pops'
                        if lcls(g['rt']).startswith('own_net'):
                            own += g['mm']
                        else:
                            oth += g['mm']
        out.append(f"{b[:14]} {root}: legs {n} ok {ok} | max_pops {mp} | own {round(own)} | other {round(oth)} | cap {cap}")
Path('runs/builder/e364/step1.txt').write_text('\n'.join(out) + '\n')
print('\n'.join(out))
