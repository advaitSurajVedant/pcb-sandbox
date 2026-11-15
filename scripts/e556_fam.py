import collections, json, re
rows = json.load(open("runs/builder/e556/rows.json"))
f = collections.Counter(); n = collections.Counter(); g = collections.Counter(); ref=collections.Counter()
for t, k, req, act, items, pos in rows:
    p = [i for i in items if "pad" in i][0]; o = [i for i in items if "pad" not in i][0]
    m = re.search(r"pad (\S+) \[([^\]]*)\] of (\w+)", p)
    ref[re.sub(r"\d+","",m.group(3))] += 1
    f[m.group(3)] += 1
    n[(m.group(2), re.search(r"\[([^\]]*)\]", o).group(1))] += 1
    g[re.search(r"on (\S+)", o).group(1) if "on " in o else "via"] += 1
print("refprefix", ref.most_common(6)); print("padref", f.most_common(8)); print("nets pad/other", n.most_common(6)); print(g)
