import re,math,json,sys
t=open('ribbon.kicad_pcb').read()
ids=dict(re.findall(r'\(net (\d+) "([^"]*)"\)',t))
for m in re.finditer(r'\(segment\s+\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)\s*\(width ([\d.]+)\)\s*\(layer "?([^")\s]+)"?\).*?\(net (\d+)\)',t,flags=re.S):
    a=[float(m.group(i)) for i in range(1,5)]
    print(ids.get(m.group(7)),m.group(6),m.group(5),a,round(math.hypot(a[2]-a[0],a[3]-a[1]),1))
