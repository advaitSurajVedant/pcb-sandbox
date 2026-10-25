"""E094 step 1: list DSN nets by pin count; pick power nets by name; write the power net names to a json file."""
import re, sys, json, os
sys.path.insert(0, os.getcwd())
from router.fr_keepout import netorder

p = sys.argv[1]
t = open(p).read()
n0 = t.find("(network")
c0 = t.find("(class", n0)
bl = netorder._blocks(t, n0, c0)
rows = []
for a, b, name in bl:
    rows.append((len(re.findall(r"\S+-\S+", t[a:b])), name))
rows.sort(reverse=True)
pw = re.compile(r'(^|[/_])(A?GND|GNDA|GNDD|VCC|VDD|VSS|VEE|VBUS|AVCC|DVCC|VREF|\+?-?\d+V\d*|\+?-?\d+\.\d+V)\b', re.I)
power = [(n, nm) for n, nm in rows if pw.search(nm.strip('"'))]
print(len(rows), "nets;", sum(n - 1 for n, _ in rows), "conn")
print("power by name:", len(power), sum(n - 1 for n, _ in power), "conn")
print(power[:25])
print("top non-power:", [r for r in rows if r not in power][:8])
json.dump([nm for _, nm in power], open(sys.argv[2], "w"))
