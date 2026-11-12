import re, sys
for a in ("S0", "S1"):
    for f in ("board.dsn", "board.ses", "p2-0.dsn", "p2-0.ses", "p2-1.dsn", "p2-1.ses"):
        try:
            t = open(f"runs/builder/e511/{a}/fr-work/{f}", errors="ignore").read()
        except OSError:
            continue
        w = len(re.findall(r'\(wire\s*\(path[^)]*\)\s*\(net\s+"?[^")\s]*KK[012]\b', t))
        w2 = len(re.findall(r'KK[012]', t))
        print(a, f, "kkwire", w, "kkmentions", w2, "bytes", len(t))
