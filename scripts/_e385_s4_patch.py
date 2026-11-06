p = 'scripts/section_route3.py'
s = open(p).read()
NEW = '''def split_islands(src, dst, keep, open_nets):
    """E385 s4: in a temp copy, every NOT-lifted net that has opens is split into one net per connected piece
    (tracks+pads BFS; the biggest piece keeps the name), so the window DSN has no open connection outside the lifted
    nets. Nets that carry a zone are left alone. Returns number of new nets."""
    b = pcbnew.LoadBoard(str(src))
    zn = {z.GetNetname() for z in b.Zones() if not z.GetIsRuleArea()}
    items = {}
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            n = pd.GetNetname()
            if n in open_nets and n not in keep and n not in zn:
                items.setdefault(n, []).append(pd)
    for t in b.GetTracks():
        n = t.GetNetname()
        if n in open_nets and n not in keep and n not in zn:
            items.setdefault(n, []).append(t)
    conn = b.GetConnectivity()
    made = 0
    for n, its in items.items():
        seen, isl = set(), []
        byu = {x.m_Uuid.AsString(): x for x in its}
        for x in its:
            if x.m_Uuid.AsString() in seen:
                continue
            comp, st = [], [x]
            seen.add(x.m_Uuid.AsString())
            while st:
                c = st.pop()
                comp.append(c)
                nb = list(conn.GetConnectedTracks(c))
                if c.GetClass() != "PAD":
                    nb += list(conn.GetConnectedPads(c))
                for y in nb:
                    u = y.m_Uuid.AsString()
                    if u in byu and u not in seen:
                        seen.add(u)
                        st.append(byu[u])
            isl.append(comp)
        isl.sort(key=len, reverse=True)
        for k, comp in enumerate(isl[1:], 1):
            ni = pcbnew.NETINFO_ITEM(b, f"{n}_ISL{k}")
            b.Add(ni)
            for c in comp:
                c.SetNet(ni)
            made += 1
    pcbnew.SaveBoard(str(dst), b)
    F._sidecars(src, dst)
    return made


def make_dsn(lifted, inp, nets, work, box):
    tree = sexpr.parse_file(inp)'''
s = s.replace('''def make_dsn(lifted, inp, nets, work, box):
    tree = sexpr.parse_file(inp)''', NEW)
s = s.replace('''    kicad_py.run("export-dsn", lifted, dsn)''', '''    lifted_x = lifted
    if os.environ.get("S4", "1") == "1":
        lifted_x = work / "split.kicad_pcb"
        split_islands(lifted, lifted_x, set(nets), set(OPEN_NETS))
    kicad_py.run("export-dsn", lifted_x, dsn)''')
s = s.replace("MAXNETS = 10\n", "MAXNETS = 10\nOPEN_NETS = {}\n")
s = s.replace("    bk, bopen = F.vkeys(bd), open_by_net(bd)\n", "    bk, bopen = F.vkeys(bd), open_by_net(bd)\n    OPEN_NETS.clear(); OPEN_NETS.update(bopen)\n")
s = s.replace("s3work", "s4work").replace('OUT / "s3"', 'OUT / "s4"').replace('"s3.md"', '"s4.md"')
open(p, 'w').write(s)
