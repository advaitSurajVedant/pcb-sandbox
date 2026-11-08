import re, pathlib, sys
R = pathlib.Path('runs/eval/fr-keepout@v64-e14-c3/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0/fr-work')
for f in ('board.dsn', 'p2-0.dsn', 'p2-1.dsn'):
    t = (R / f).read_text()
    w = re.findall(r'\(wire\s*\(path\s+\S+\s+[\d.]+\s+[\d. -]+\)\s*\(net\s+"?([^")\s]+)', t)
    print(f, 'wires', t.count('(wire'), 'nets with wire', len(set(w)), 'CPU/D4' , sum(1 for x in w if 'CPU/D4' in x), 'CPU/A10', sum(1 for x in w if 'CPU/A10' in x))
