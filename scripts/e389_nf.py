import re, sys
from collections import Counter
t = open(sys.argv[1]).read()
net = t.split('(network', 1)[1]
decl = set(m.group(1) for m in re.finditer(r'\n    \(net ("[^"]+"|\S+)\s*\n', net))
w = [m.group(1) for m in re.finditer(r'\((?:wire|via)[^\n]*\(net ("[^"]+"|[^\s)]+)\)', t)]
miss = [x for x in w if x not in decl]
print(len(decl), len(w), len(miss), Counter(miss).most_common(8))
