import re,sys
t=open(sys.argv[1]).read(); ref=sys.argv[2]; pin=sys.argv[3]
m=re.search(r'\(place %s ([-\d.]+) ([-\d.]+) (\w+) ([-\d.]+)'%re.escape(ref),t); print(m.group(0))
x,y=float(m.group(1)),float(m.group(2))
i=t.find('(pin',0)
net=None
for nm in re.finditer(r'\(net ("[^"]+"|\S+)\s*\n?\s*\(pins ([^)]*)\)',t):
    if '%s-%s'%(ref,pin) in nm.group(2).split(): net=nm.group(1)
print('net',net)
for w in re.finditer(r'\(wire \((path (\S+) ([\d.]+)([^)]*))\)\s*\(net %s\)[^\n]*'%re.escape(net),t):
    c=[float(a) for a in w.group(4).split()]
    pts=list(zip(c[::2],c[1::2]))
    if any(abs(px-x)<3000 and abs(py-y)<3000 for px,py in pts): print('W',w.group(2),pts)
for v in re.finditer(r'\(via (\S+) ([-\d.]+) ([-\d.]+)\)\s*\(net %s\)'%re.escape(net),t):
    if abs(float(v.group(2))-x)<3000 and abs(float(v.group(3))-y)<3000: print('V',v.groups())
