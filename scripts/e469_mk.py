s = open('scripts/e468_s2.py').read()
s = s.replace('E468 s2', 'E469 s1').replace('Writes runs/builder/e468/s2.json', 'Writes runs/builder/e469/s1*.json')
s = s.replace('''                if L == padl[c]: L = other(padl[c]); moved = True
                break''', '''                moved = True
                break''')
s = s.replace('''        new.append((s["net"], L, pt(a, b, t0), pt(a, b, t1), s["w"], moved))''', '''        if moved:
            removed[c2] += math.dist(a, b) * (t1 - t0)
            continue
        new.append((s["net"], L, pt(a, b, t0), pt(a, b, t1), s["w"], False))''')
s = s.replace('''            if inz(pm, z):
                moved = True''', '''            if inz(pm, z):
                moved = True; c2 = c''')
s = s.replace('new = []   #', 'removed = collections.defaultdict(float)\nnew = []   #')
i = s.index('pinv = []'); j = s.index('import sys')
s = s[:i] + '''pinv = []
for r in rows:
    if r["th"] or not r.get("via_pos"): continue
    pinv.append((r["net"], tuple(r["via_pos"][0]), VD))
''' + s[j:]
s = s.replace('runs/builder/e468/s2_nopin.json" if NOPIN else "runs/builder/e468/s2.json"', 'runs/builder/e469/s1_cut.json" if NOPIN else "runs/builder/e469/s1_pin.json"')
s = s.replace('padconf = sum(math.dist(q[2], q[3]) for q in new if q[5] and pad_hit(q))', 'padconf = sum(math.dist(q[2], q[3]) for q in new if pad_hit(q))\nvl = 0\nfor (n, p, d) in pinv:\n    for q in new:\n        if q[0] != n and dseg(p, q[2], q[3]) - d / 2 - q[4] / 2 < CLR - TOL: vl += 1; break')
s = s.replace('orig_mm=', 'removed={k: round(v, 1) for k, v in removed.items()}, pin_via_lane=vl, nvia_pin=len(pinv), orig_mm=')
s = s.replace('"moved_pad_conflict_mm", "orig_mm"', '"moved_pad_conflict_mm", "orig_mm", "removed", "pin_via_lane", "nvia_pin"')
open('scripts/e469_s1.py', 'w').write(s)
