import re,json,collections
t=open('runs/eval/fr-keepout@v71-e14-t1/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0/input.kicad_pcb').read()
rot={};fp=0
for m in re.finditer(r'\(footprint "([^"]+)"\s*\(layer "([^"]+)"\)\s*\(uuid "[^"]*"\)\s*\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)(.*?)\(property "Reference" "([^"]+)"',t,re.S):
    rot[m.group(7)]=(float(m.group(5) or 0),m.group(1))
rows=json.load(open('runs/builder/e556/rows.json'))
c=collections.Counter();pads=set()
for r in rows:
    for s in r[4]:
        m=re.match(r'PTH pad (\S+) \[.*\] of (\S+)',s)
        if m: pads.add((m.group(2),m.group(1)))
for ref,p in pads: c[rot.get(ref,(None,))[0]]+=1
print(len(pads),dict(c))
allr=collections.Counter(v[0] for v in rot.values());print(dict(allr))
