p='router/fr_keepout/snap_ends.py'
s=open(p).read()
s=s.replace("def split_tjunctions(text, tol_um=25.0):","def split_tjunctions(text, tol_um=25.0, keep=None):")
s=s.replace("""            if any(j != i and nn2 == nn and ly2 == ly and any(math.hypot(x - a, y - b) <= 1.0 for a, b in p2)
                   for j, (nn2, ly2, p2) in enumerate(W)):
                continue
            best = None""","""            if any(math.hypot(x - a, y - b) <= 15.0 for a, b in (keep or {}).get(nn, [])):
                continue  # on a pad or via: the pad snap handles it
            best = None""")
s=s.replace("    text, tj = split_tjunctions(text)\n    pads, vias = _pads(text)","""    pads, vias = _pads(text)
    keep = {n: [(p[0], p[1]) for p in ps] for n, ps in pads.items()}
    for n, vs in vias.items():
        keep.setdefault(n, []).extend((a, b) for a, b, _ in vs)
    text, tj = split_tjunctions(text, 25.0, keep)""")
open(p,'w').write(s)
