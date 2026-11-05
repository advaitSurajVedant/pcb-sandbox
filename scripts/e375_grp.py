import json, sys
d = json.load(open(sys.argv[1]))
g = d['groups'][int(sys.argv[2])]
print({k: g.get(k) for k in ('wires', 'laid', 'why', 'laid_wires', 'length_mm')}, d['dbg'][:4])
