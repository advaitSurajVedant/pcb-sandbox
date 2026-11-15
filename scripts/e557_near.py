import re,math
D='runs/eval/fr-keepout@v71-e14-t1/dev-v2-rs2/pcbench__Aleste-520EX_aleste/'
t=open(D+'s0/stages/01-import.kicad_pcb').read()
for m in re.finditer(r'\(via\s+\(at ([-\d.]+) ([-\d.]+)\)\s*\(size ([\d.]+)\)\s*\(drill ([\d.]+)',t):
    x,y=float(m.group(1)),float(m.group(2))
    if math.hypot(x-195.58,y-76.2)<2.5: print(x,y,m.group(3),m.group(4))
s=open(D+'s0/fr-work/board.ses').read()
for m in re.finditer(r'\(via\s+\S+\s+(-?[\d.]+)\s+(-?[\d.]+)',s):
    x,y=float(m.group(1))/10000,-float(m.group(2))/10000
    if math.hypot(x-195.58,y-76.2)<2.5: print('ses',x,y)
