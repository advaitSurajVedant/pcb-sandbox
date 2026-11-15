import json, re
d = json.load(open("runs/builder/e548/bundles.json"))["list"]
bn = {}
for i, b in enumerate(d):
    for n in b["nets"]: bn.setdefault(n, []).append(i)
for k in ["/A11", "/D1", "/D2", "/D5", "/D7", "/KB5", "/KB6", "/~{HALT}", "/~{NMI}", "/~{RFSH}", "/~{WAIT}", "~{RESET}"]:
    print(k, bn.get(k))
r = json.load(open("runs/builder/e548/step1.json"))["rows"]
for x in r:
    if x["key"] or x["detour_ok"]: print(x)
import collections
print(collections.Counter((x["edges_tested"], x["detour_ok"]) for x in r))
