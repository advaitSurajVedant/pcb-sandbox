import json, re
from pathlib import Path
rows = [json.loads(l) for l in open('runs/builder/e369/plain/rows34.jsonl')]
v0 = {r['board']: r for r in rows if r['arm'] == 'V0'}
out = []
for b, r in v0.items():
    p = Path.home() / 'pcb-data/pcbench' / b / 'unrouted.kicad_pcb'
    f = Path('runs/structure-freeze/dev-v2-rs2/pcbench__' + b / 'input.kicad_pcb') if False else Path('runs/structure-freeze/dev-v2-rs2') / ('pcbench__' + b) / 'input.kicad_pcb'
    t = (f if f.exists() else p).read_text(errors='replace')
    out.append((r.get('secs'), r.get('status'), len(re.findall(r'\(pad ', t)), b[:25]))
for o in sorted(out, key=lambda x: (x[0] or 0)):
    print(o)
