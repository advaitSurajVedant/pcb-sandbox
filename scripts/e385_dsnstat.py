import re, sys
t = open(sys.argv[1]).read()
i = t.index('(network')
net = re.findall(r'\(net ("[^"]*"|\S+)\s*(?:\(type [^)]*\))?\s*\(pins ([^)]*)\)', t[i:])
multi = [n for n, p in net if len(p.split()) > 1]
print("nets", len(net), "multipin", len(multi), "isl", sum('_ISL' in n for n in multi), "wires", t.count('(wire'))
print(multi[:12])
