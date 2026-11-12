import re
for a in ("S0", "S1"):
    base = f"runs/builder/e511/{a}/fr-work/"
    for f in ("board.dsn", "board.ses", "p2-0.dsn", "p2-1.dsn"):
        L = open(base + f, errors="ignore").read().split("\n")
        res = {}
        for k in ("KK0", "KK1", "KK2"):
            nw = sum(1 for l in L if "(wire" in l and f'/{k}"' in l)
            ty = {}
            for l in L:
                if "(wire" in l and f'/{k}"' in l:
                    m = re.search(r"\(type (\w+)\)", l); ty[m.group(1) if m else "normal"] = ty.get(m.group(1) if m else "normal", 0) + 1
            res[k] = (nw, ty)
        if f.endswith("ses"):
            for i, l in enumerate(L):
                if re.search(r'\(net "[^"]*/KK[012]"', l):
                    j = i + 1
                    while j < len(L) and not L[j].startswith("      (net "): j += 1
                    res["ses" + l.strip()[-5:]] = ("paths", sum(1 for x in L[i:j] if "(path" in x), "vias", sum(1 for x in L[i:j] if "(via" in x))
        print(a, f, res)
