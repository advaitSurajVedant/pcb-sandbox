s = open("scripts/e472_s1.py").read()
def rep(a, b):
    global s
    assert a in s, a
    s = s.replace(a, b, 1)
rep('"""E472 s1:', '"""E472 s2 (from s1; env E472_ROW=a|b|c: a flip rows only, b turn-aware only, c both; E472_PADM=box|euclid for the pad gate):')
rep('if FLIP: print("flipped sides of", FLIP)', '''ROW = os.environ.get("E472_ROW", "c")
if ROW in ("a", "c"):
    for gk_ in GK:
        g_ = groups[gk_]; ax_ = g_["ax"]
        cg = np.mean([pc[ax_] for pc in g_["pcs"]])
        oth = []
        for bi_, end_ in g_["bundles"]:
            b_ = B[bi_]; oe = "pcb" if end_ == "a" else "pca"
            oth += [pc[ax_] for pc in b_[oe]]
        want = 1 if np.mean(oth) > cg else -1
        if SIDE[gk_] != want: print("auto flip", gk_[0], SIDE[gk_], "->", want)
        SIDE[gk_] = want
    resv.update({gk_: groups[gk_]["rect"][SIDE[gk_]] for gk_ in GK})
    for gk_ in GK:
        g_ = groups[gk_]
        g_["F"] = {lay: group_F(g_["pins"], g_["pcs"], g_["ax"], SIDE[gk_], lay, g_["nl"]) for lay in (BL, FL)}
        g_["Fmax"] = max(g_["F"].values())
        for lay in (BL, FL): gF[(gk_, lay)] = g_["F"][lay]
if FLIP: print("flipped sides of", FLIP)''')
rep('OUT = "runs/builder/e472%s/" % ("_" + "".join(FLIP).replace("@", "") if FLIP else "")', 'OUT = "runs/builder/e472/s2_%s/" % ROW')
rep('def taper_end(', '''def jump_astar(fr, viaok, Ta, Tb, la, lb, hop, lmin):
    """turn-aware: path = straight runs of length >= lmin (or one run Ta->Tb), 8 directions; via only at a node. returns [(layer,x,y)] or None"""
    dirs = [(1, 0), (0, 1), (-1, 0), (0, -1), (0.70710678, 0.70710678), (-0.70710678, 0.70710678), (0.70710678, -0.70710678), (-0.70710678, -0.70710678)]
    RL = [lmin * k for k in (1, 1.5, 2, 3, 4, 6, 8, 12, 16, 24)]
    smp = np.arange(0, RL[-1] + 0.025, 0.025)
    def key(l, x, y, u): return (l, round(x * 10), round(y * 10), u)
    def maxrun(l, x, y, d):
        xs = x + d[0] * smp; ys = y + d[1] * smp
        rr = np.rint((ys - my0) / mG).astype(int); cc = np.rint((xs - mx0) / mG).astype(int)
        ok = (rr >= 0) & (rr < mH) & (cc >= 0) & (cc < mW)
        v = np.zeros(len(smp), bool); v[ok] = fr[l][rr[ok], cc[ok]]
        bad = np.nonzero(~v)[0]
        return smp[bad[0] - 1] if len(bad) else smp[-1]
    st0 = key(la, Ta[0], Ta[1], 0)
    pos = {st0: (la, Ta[0], Ta[1])}; g0 = {st0: 0.0}; par = {}
    pq = [(math.dist(Ta, Tb), 0.0, st0)]; pops = 0
    while pq:
        f, g, st = heapq.heappop(pq)
        if g0.get(st, 1e18) < g - 1e-9: continue
        pops += 1
        if pops > 60000: return None
        l, x, y = pos[st]; u = st[3]
        if l == lb and (not hop or u == 1):
            dg = math.dist((x, y), Tb)
            if dg < 1e-6 or (dg >= lmin and los(fr[l], (x, y), Tb)) or (st == st0 and los(fr[l], (x, y), Tb)):
                path = [pos[st]]; s_ = st
                while s_ in par: s_ = par[s_]; path.append(pos[s_])
                path = path[::-1]; path.append((l, Tb[0], Tb[1]))
                return path
        if hop and u == 0 and l == la:
            r_, c_ = cell(x, y)
            nl = BL if l == FL else FL
            if inb(r_, c_) and viaok[r_, c_] and fr[nl][r_, c_]:
                ns = key(nl, x, y, 1); ng = g + VIAPEN
                if ng < g0.get(ns, 1e18):
                    g0[ns] = ng; par[ns] = st; pos[ns] = (nl, x, y)
                    heapq.heappush(pq, (ng + math.dist((x, y), Tb), ng, ns))
        for d in dirs:
            mr = maxrun(l, x, y, d)
            for L_ in RL:
                if L_ > mr: break
                nx, ny = x + d[0] * L_, y + d[1] * L_
                ns = key(l, nx, ny, u)
                ng = g + L_
                if ng < g0.get(ns, 1e18):
                    g0[ns] = ng; par[ns] = st; pos[ns] = (l, nx, ny)
                    heapq.heappush(pq, (ng + math.dist((nx, ny), Tb), ng, ns))
    return None


def taper_end(''')
rep('''    cp = astar(fr, viaok, cell(*Ta), cell(*Tb), la, lb, hop)
    if cp is None: info["why"] = "no path"; return None, info
    pts = [(mx0 + c * mG, my0 + r * mG) for (_, r, c) in cp]
    lays = [p_[0] for p_ in cp]
    pts[0] = Ta; pts[-1] = Tb''', '''    if ROW in ("b", "c"):
        lmin = (n - 1) * pe + 0.1
        cp = jump_astar(fr, viaok, Ta, Tb, la, lb, hop, lmin)
        if cp is None: info["why"] = "no path (turn-aware)"; return None, info
        pts = [(x_, y_) for (_, x_, y_) in cp]
    else:
        cp = astar(fr, viaok, cell(*Ta), cell(*Tb), la, lb, hop)
        if cp is None: info["why"] = "no path"; return None, info
        pts = [(mx0 + c * mG, my0 + r * mG) for (_, r, c) in cp]
    pts[0] = Ta; pts[-1] = Tb''')
rep('exec(TAIL, globals())', '''_ph_orig = pad_hit
def pad_hit_euclid(net, lay, a, b, wd):
    m = wd / 2 + CLR - TOL
    k = max(2, int(math.dist(a, b) / 0.05))
    for p in pads:
        if p.GetNetCode() == net or not p.IsOnLayer(lay): continue
        x0, y0, x1, y1 = pbox[id(p)]
        if max(a[0], b[0]) < x0 - m or min(a[0], b[0]) > x1 + m or max(a[1], b[1]) < y0 - m or min(a[1], b[1]) > y1 + m: continue
        for i in range(k + 1):
            t = i / k; x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t
            dx = max(x0 - x, 0, x - x1); dy = max(y0 - y, 0, y - y1)
            if dx * dx + dy * dy < m * m: return True
    return False
if os.environ.get("E472_PADM", "box") == "euclid": pad_hit = pad_hit_euclid
exec(TAIL, globals())
ALT = {}
for nm_, fn_ in (("box", _ph_orig), ("euclid", pad_hit_euclid)):
    tot = lane = 0.0
    for q in pieces:
        if fn_(netcode[q["net"]], q["layer"], q["a"], q["b"], q["w"]):
            L_ = math.dist(q["a"], q["b"]); tot += L_; lane += L_ if q["pin"] is None else 0
    ALT[nm_] = (round(tot, 1), round(lane, 1))
print("PADMODEL total/lane mm", ALT)''')
open("scripts/e472_s2.py", "w").write(s)
