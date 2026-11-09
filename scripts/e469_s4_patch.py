src=open("scripts/e469_s4.py").read().split("\n")
# lines 165..200 (1-based) replaced
i0=164
i1=next(i for i,l in enumerate(src) if l.startswith("bad = set()"))
new='''# ---- first piece: lane starts AT the fan end lb (start-fan = 0 by construction) and rejoins the old lay with an axis run + one 45 deg bend (no straight patch)
pieces = []; vias = []; conn = {}; connidx = set()
for g in groups:
    for p_ in g["pcs"]: pieces.append(p_)
    vias += g["vs"]
def paths(a, e, ax, sg):
    lat = 1 - ax
    da = (e[ax] - a[ax]) * sg; dl = e[lat] - a[lat]; s = 1 if dl >= 0 else -1; out = []
    def mk(u, v):
        r = [0, 0]; r[ax] = u; r[lat] = v; return tuple(r)
    if da >= abs(dl):
        out.append([a, mk(a[ax] + sg * (da - abs(dl)), a[lat]), e])      # axis run, then 45 deg
        out.append([a, mk(a[ax] + sg * abs(dl), a[lat] + dl), e])         # 45 deg, then axis run
    elif da > 0:
        out.append([a, mk(a[ax] + sg * da, a[lat] + s * da), e])         # 45 deg, then lateral run
        out.append([a, mk(a[ax], e[lat] - s * da), e])
    out.append([a, e])
    return [[p for k, p in enumerate(pp) if k == 0 or math.dist(p, pp[k - 1]) > 1e-6] for pp in out]
def path_ok(pin, n, l, pp):
    return all(conn_ok(pin, n, l, pp[k], pp[k + 1]) for k in range(len(pp) - 1))
def conn_ok(pin, n, l, a, b):
    if pad_hit_pt(n, l, a, b, TW): return False
    for (n2, l2, e, f, w2) in new:
        if n2 != n and l2 == l and sdist(a, b, e, f) - TW / 2 - w2 / 2 < CLR - TOL: return False
    for (pin2, n2, l2, e, f, w2) in pieces:
        if n2 != n and l2 == l and sdist(a, b, e, f) - TW / 2 - w2 / 2 < CLR - TOL: return False
    for (pin2, n2, p) in vias:
        if n2 != n and dseg(p, a, b) - TW / 2 - VD / 2 < CLR - TOL: return False
    return True
def add_path(q, l, pp):
    q["E"] = (pp[-1], l); q["fp"] = pp
    for k in range(len(pp) - 1):
        connidx.add(len(pieces)); pieces.append((q["pin"], q["net"], l, pp[k], pp[k + 1], TW))
    conn[q["pin"]] = round(sum(math.dist(pp[k], pp[k + 1]) for k in range(len(pp) - 1)), 2)
SGN = {}
for g in groups:
    for q in g["G"]: SGN[q["pin"]] = (g["ax"], g["sg"])
for g in groups:
    for q in g["G"]:
        q["E"] = None; ax, sg = SGN[q["pin"]]
        cand = [(e, l) for (n, l, a, b, w) in new if n == q["net"] for e in (a, b) if not any(inz(e, z) for z in zones)]
        cand = sorted(set(cand), key=lambda x: math.dist(x[0], q["lb"]) + (0 if x[1] == q["Lr"] else 100))
        for x in cand[:8]:
            for pp in paths(q["lb"], x[0], ax, sg):
                if path_ok(q["pin"], q["net"], x[1], pp): add_path(q, x[1], pp); break
            if q["E"]: break
        if not q["E"] and cand:
            x = cand[0]; add_path(q, x[1], paths(q["lb"], x[0], ax, sg)[0])
'''.split("\n")
# drop old 'cut ends on zone boundary' fallback block: it's between old connector loop and bad=
src[i0:i1]=new
open("scripts/e469_s4.py","w").write("\n".join(src))
