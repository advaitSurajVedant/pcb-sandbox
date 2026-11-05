"""E360 step A table: failed-leg mm per class, fix2 (RESF) vs lay (SW1T, RES) legs348 logs -> runs/builder/e360/fix2.txt"""
import json, sys
from pathlib import Path
sys.path.insert(0, 'scripts')
from e352_table_cls import lcls
B = ['decelerator4030_decelerator4030', 'poncho_fpga_fpga-dongle']
out = ['board arm | legs logged | failed mm by class (partial logs for fix2: lay cap 420 s, 580 s wall)']
for b in B:
    for root, a in (('lay', 'SW1T'), ('lay', 'RES'), ('fix2', 'RESF')):
        p = Path('runs/builder/e360') / root / 'work' / b / a / 'legs348.jsonl'
        s, n, ok = {}, 0, 0
        if p.exists():
            for l in p.read_text().splitlines():
                for g in json.loads(l).get('legs', []):
                    n += 1; ok += bool(g['ok'])
                    if not g['ok']:
                        k = lcls(g['rt']); s[k] = round(s.get(k, 0) + g['mm'])
        out.append(f"{b[:14]} {a}: legs {n} ok {ok} | {s}")
Path('runs/builder/e360/fix2.txt').write_text('\n'.join(out) + '\n')
print('\n'.join(out))
