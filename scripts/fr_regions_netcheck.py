"""Check that fixed wires/vias in a DSN use the exact net token of the network section.
Usage: fr_regions_netcheck.py board.dsn"""
import re
import sys

t = open(sys.argv[1]).read()
n0 = t.find("(network")
toks = {m.group(1) for m in re.finditer(r'\(net\s+("[^"]*"|[^\s"()]+)', t[n0:t.find("(wiring", n0) if t.find("(wiring", n0) > 0 else len(t)])}
fixed = re.findall(r'\((?:wire|via)\b[^\n]*?\(net\s+("[^"]*"|[^\s"()]+)\)\s*\(type fix\)', t)
bad = [x for x in fixed if x not in toks]
print(f"fixed items {len(fixed)} matched {len(fixed) - len(bad)} unmatched {len(bad)}")
for x in list(dict.fromkeys(bad))[:3]:
    print("  unmatched e.g.", x)
