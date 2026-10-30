p = "router/bundle_after.py"
s = open(p).read()

helpers = '''
def _strip(src, dst, nets):
    """free board for the path search: every track and via of a net outside `nets` removed."""
    import pcbnew
    b = pcbnew.LoadBoard(str(src))
    n = 0
    for t in list(b.GetTracks()):
        if t.GetNetname() not in nets:
            b.Remove(t)
            n += 1
    pcbnew.SaveBoard(str(dst), b)
    copy_rules(src, dst)
    return n


def _sd(p, q, r, s):
    """distance between segments pq and rs (mm tuples)."""
    def pt(a, b, c):
        dx, dy = c[0] - b[0], c[1] - b[1]
        L = dx * dx + dy * dy
        u = 0.0 if L == 0 else max(0.0, min(1.0, ((a[0] - b[0]) * dx + (a[1] - b[1]) * dy) / L))
        return ((a[0] - b[0] - u * dx) ** 2 + (a[1] - b[1] - u * dy) ** 2) ** 0.5

    def cross(a, b, c, d):
        def o(x, y, z):
            return (y[0] - x[0]) * (z[1] - x[1]) - (y[1] - x[1]) * (z[0] - x[0])
        return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0
    if cross(p, q, r, s):
        return 0.0
    return min(pt(p, r, s), pt(q, r, s), pt(r, p, q), pt(s, p, q))


def _room(ripped, laid_free, dst, nets, maxnets):
    """Remove from `ripped` the tracks/vias of other nets that lie within clearance of the copper the core laid for `nets` on the
    free board. Writes dst and dst.rm (the names of the nets cut). Returns the number of nets cut (-1 if over maxnets)."""
    import pcbnew
    MM = 1e6
    bf = pcbnew.LoadBoard(str(laid_free))
    br = pcbnew.LoadBoard(str(ripped))
    try:
        clr = br.GetDesignSettings().m_NetSettings.GetDefaultNetclass().GetClearance() / MM
    except Exception:  # noqa: BLE001
        clr = 0.2
    clr = max(clr, 0.2)

    def key(t):
        return (t.GetClass(), t.GetLayer(), t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y, t.GetNetname())
    have = {key(t) for t in br.GetTracks() if t.GetNetname() in nets}
    new = []
    for t in bf.GetTracks():
        if t.GetNetname() in nets and key(t) not in have:
            via = t.GetClass() == "PCB_VIA"
            a = (t.GetStart().x / MM, t.GetStart().y / MM)
            e = a if via else (t.GetEnd().x / MM, t.GetEnd().y / MM)
            new.append((via, t.GetLayer(), a, e, (t.GetWidth() if not via else t.GetWidth(t.GetLayer())) / MM / 2))
    cut, names = [], set()
    for t in list(br.GetTracks()):
        if t.GetNetname() in nets:
            continue
        via = t.GetClass() == "PCB_VIA"
        a = (t.GetStart().x / MM, t.GetStart().y / MM)
        e = a if via else (t.GetEnd().x / MM, t.GetEnd().y / MM)
        hw = t.GetWidth() / MM / 2 if not via else t.GetWidth(t.GetLayer()) / MM / 2
        for nv, nl, na, ne, nhw in new:
            if not (via or nv) and nl != t.GetLayer():
                continue
            if nv and not via and not t.IsOnLayer(nl) and False:
                continue
            if _sd(a, e, na, ne) < hw + nhw + clr:
                cut.append(t)
                names.add(t.GetNetname())
                break
    if len(names) > maxnets:
        return -1
    for t in cut:
        br.Remove(t)
    pcbnew.SaveBoard(str(dst), br)
    copy_rules(ripped, dst)
    Path(str(dst) + ".rm").write_text(json.dumps(sorted(names)))
    return len(names)

'''
s = s.replace("\ndef unlock(src, dst, nets=None):", helpers + "\ndef unlock(src, dst, nets=None):")
s = s.replace('''        elif a[1] == "unlock":''', '''        elif a[1] == "strip":
            print("\\nRESULT=%d" % _strip(a[2], a[3], set(json.loads(Path(a[4]).read_text()))))
        elif a[1] == "room":
            print("\\nRESULT=%d" % _room(a[2], a[3], a[4], set(json.loads(Path(a[5]).read_text())), int(a[6])))
        elif a[1] == "unlock":''')
open(p, "w").write(s)
