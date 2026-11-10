"""E497 s3 step 2: straight pin-to-pin lines of 120-ch connections crossing the 12 open ones; 2-colour; csv."""
import json, math, pcbnew
R = 'runs/eval/fr-keepout@v65-e14-c3/dev-v2-rs2/pcbench__kitspace_120-channel-test-board/s0/'
d = json.load(open('runs/autopsy/fr-keepout@v65-e14-c3/dev-v2-rs2/pcbench__kitspace_120-channel-test-board.json'))
b = pcbnew.LoadBoard(R + 'input.kicad_pcb')
mm = pcbnew.ToMM
opens = {o['net']: (tuple(o['a']), tuple(o['b'])) for o in d['list']}
pads = {}
for p in b.GetPads():
    n = p.GetNetname()
    if n:
        pads.setdefault(n, []).append((mm(p.GetPosition().x), mm(p.GetPosition().y)))


def mst(P):
    inn = [P[0]]
    rest = P[1:]
    E = []
    while rest:
        best = min(((math.hypot(a[0] - c[0], a[1] - c[1]), a, c) for a in inn for c in rest), key=lambda t: t[0])
        E.append((best[1], best[2]))
        inn.append(best[2])
        rest.remove(best[2])
    return E


conns = []
for n, P in pads.items():
    if n in opens:
        conns.append((n, opens[n][0], opens[n][1], True))
        continue
    if len(P) < 2 or len(P) > 400 or n.startswith('GND'):
        continue
    for a, c in mst(P):
        conns.append((n, a, c, False))


def ccw(A, B, C):
    return (C[1] - A[1]) * (B[0] - A[0]) - (B[1] - A[1]) * (C[0] - A[0])


def cross(l1, l2):
    a, c, p, q = l1[1], l1[2], l2[1], l2[2]
    if l1[0] == l2[0]:
        return False
    return ccw(a, c, p) * ccw(a, c, q) < 0 and ccw(p, q, a) * ccw(p, q, c) < 0


O = [c for c in conns if c[3]]
sel = [c for c in conns if c[3] or any(cross(c, o) for o in O)]
idx = dict(enumerate(sel))
adj = {i: [j for j in idx if j != i and cross(idx[i], idx[j])] for i in idx}
col = {}
bad = 0
for s in sorted(idx, key=lambda i: -len(adj[i])):
    if s in col:
        continue
    col[s] = 0
    st = [s]
    while st:
        u = st.pop()
        for v in adj[u]:
            if v not in col:
                col[v] = 1 - col[u]
                st.append(v)
            elif col[v] == col[u]:
                bad += 1
cr_left = {i: sum(1 for j in adj[i] if col[j] == col[i]) for i in idx}
rows = ['net,a_x,a_y,b_x,b_y,open,layer,crossings_left,vias']
for i, c in idx.items():
    L = 'F.Cu' if col[i] == 0 else 'B.Cu'
    rows.append('%s,%.3f,%.3f,%.3f,%.3f,%d,%s,%d,%d' % (c[0], c[1][0], c[1][1], c[2][0], c[2][1], c[3], L, cr_left[i], 2 if L == 'B.Cu' else 0))
open('runs/builder/e497/s3_split.csv', 'w').write('\n'.join(rows) + '\n')
nb_open = sum(1 for i, c in idx.items() if c[3] and col[i] == 1)
print(json.dumps(dict(open_lines=len(O), selected=len(sel), crossers=len(sel) - len(O), bad_edges=bad // 2, open_on_B=nb_open,
                      on_B=sum(col.values()), vias_added=2 * sum(col.values()), crossings_left=sum(cr_left.values()) // 2,
                      nets=len({c[0] for c in sel}))))
