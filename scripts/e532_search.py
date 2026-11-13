"""E532 part 2 (uv run): cross-group clashes; search one template per group to minimise them.
Imports the setup of e532_array.py by exec of its first part is avoided: this file re-derives what it needs."""
import runpy, collections
from shapely.strtree import STRtree

ns = runpy.run_path('scripts/e532_array.py')
rows, cells, opens, tb, vb, geoms_of, CLR = (ns[k] for k in ('rows', 'cells', 'opens', 'tb', 'vb', 'geoms_of', 'CLR'))
cand = {i: [n for n in g if n not in opens and (tb[n] or vb[n])] for i, (g, _, _) in enumerate(rows)}
cur = {i: rows[i][2]['template'] for i in cand}


def copies(i, m):
    o_m = cells[m][1]
    return [(n, gg, ly) for n in rows[i][0] for gg, ly in geoms_of(m, cells[n][1][0] - o_m[0], cells[n][1][1] - o_m[1])]


cache = {(i, m): copies(i, m) for i in cand for m in cand[i]}


def clashes(i, m):
    cnt = 0
    hit = set()
    for j in cand:
        if j == i:
            continue
        oth = cache[(j, cur[j])]
        tr = STRtree([a[1] for a in oth])
        for n, gg, ly in cache[(i, m)]:
            for k in tr.query(gg.buffer(CLR)):
                n2, g2, l2 = oth[k]
                if l2 == ly and g2.distance(gg) < CLR - 1e-6:
                    cnt += 1
                    hit.add(n)
    return cnt, len(hit)


for rnd in range(2):
    for i in cand:
        cur[i] = min(cand[i], key=lambda m: clashes(i, m)[0])
per = {i: clashes(i, cur[i]) for i in cand}
print('after template search: clash pairs', sum(v[0] for v in per.values()) // 2,
      'cells hit (sum over groups)', sum(v[1] for v in per.values()), 'of', sum(len(g) for g, _, _ in rows))
print({i: per[i][1] for i in per})
