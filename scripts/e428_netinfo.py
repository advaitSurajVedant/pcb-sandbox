import sys,re,collections
t=open(sys.argv[1]).read()
ids={}
for m in re.finditer(r'\n\t\(net (\d+) "([^"]*)"\)',t): ids[m.group(2)]=m.group(1)
segs=collections.defaultdict(list); vias=collections.Counter()
for m in re.finditer(r'\n\t\((segment|via)\b(.*?)\n\t\)',t,re.S):
    b=m.group(2); n=re.search(r'\(net (\d+)\)',b)
    if not n: continue
    if m.group(1)=="via": vias[n.group(1)]+=1
    else: segs[n.group(1)].append(re.search(r'\(layer "(\w\.Cu)"',b).group(1))
for name in sys.argv[2:]:
    i=ids.get(name); print(name,i,"segs",len(segs[i]),sorted(set(segs[i])),"vias",vias[i])
