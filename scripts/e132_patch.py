p = '/home/advait/pcb-sandbox/scripts/e132_relay.py'
s = open(p).read()


def rep(a, b):
    global s
    assert a in s, a[:50]
    s = s.replace(a, b, 1)


# stub helper: a short track that starts at a pad centre of its own net stays; the connection starts at its far end
rep("def net_pads(b, net):", '''STUB = 1.6   # mm: the finisher cannot leave a fine-pitch pad itself (grid quantization), so a pad's short first wire stays


def stubs(b):
    """{id(track): (pad_xy, far_xy, layer)} for short tracks starting on a pad centre of their own net."""
    pads = {}
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            p = pd.GetPosition()
            pads.setdefault(pd.GetNetname(), []).append((p.x / MM, p.y / MM))
    out = {}
    for t in b.GetTracks():
        if t.GetClass() != "PCB_TRACK":
            continue
        n = t.GetNetname()
        a, e = t.GetStart(), t.GetEnd()
        A, E = (a.x / MM, a.y / MM), (e.x / MM, e.y / MM)
        if math.dist(A, E) > STUB:
            continue
        ly = 0 if t.GetLayer() == pcbnew.F_Cu else 1
        for P, Q in ((A, E), (E, A)):
            if any(math.dist(P, q) < 0.02 for q in pads.get(n, [])):
                out[t.m_Uuid.AsString()] = (P, Q, ly, n)
    return out


def net_pads(b, net):''')
rep("""                out.append((p.x / MM, p.y / MM, None if (f and bk) else (0 if f else 1)))
    return out""", """                out.append((p.x / MM, p.y / MM, None if (f and bk) else (0 if f else 1)))
    st = [v for v in STUBS.values() if v[3] == net]
    res = []
    for q in out:
        hit = [v for v in st if math.dist(v[0], q[:2]) < 0.02]
        res.append((hit[0][1][0], hit[0][1][1], hit[0][2]) if hit else q)
    return res""")
rep("""    for t in list(b.GetTracks()):
        if t.GetNetname() in ws:""", """    for t in list(b.GetTracks()):
        if t.GetNetname() in ws and t.m_Uuid.AsString() not in STUBS:""")
rep("STUB = 1.6", "STUBS = {}\nSTUB = 1.6")
rep("    zn = zone_nets(base_b)\n", "    zn = zone_nets(base_b)\n    STUBS.update(stubs(base_b))\n")
rep("""            openc = ((it["a"][0], it["a"][1], None), (it["b"][0], it["b"][1], None))""",
    """            openc = tuple(_end(it["net"], it[k]) for k in ("a", "b"))""")
rep("def zone_nets(b):", '''def _end(net, xy):
    for v in STUBS.values():
        if v[3] == net and math.dist(v[0], xy) < 0.05:
            return (v[1][0], v[1][1], v[2])
    return (xy[0], xy[1], None)


def zone_nets(b):''')
open(p, 'w').write(s)
