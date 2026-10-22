import glob, re, os
rows=[]
for f in glob.glob('runs/eval/fr-keepout@v37-e10-r1/dev-v2-rs2/*/s0/input.kicad_pcb'):
    n=len(re.findall(r'\(pad ', open(f).read()))
    rows.append((n, os.path.basename(os.path.dirname(os.path.dirname(f)))[8:]))
rows.sort()
h=[i for i,r in enumerate(rows) if 'Horticulture' in r[1]][0]
for r in rows[max(0,h-5):h+6]: print(r)
