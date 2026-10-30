p = 'router/e235_job.py'
s = open(p).read()
s = s.replace('''    g = P.Grid(b, rules, cell=2.5, util=None)
''', '''    cell = float(arg("--cell", 2.5))
    g = P.Grid(b, rules, cell=cell, util=None)
    if "--see-copper" in sys.argv:
        see_copper(g, b, rules, keep)
''')
s = s.replace('"cell_mm": 2.5', '"cell_mm": cell')
NEW = '''def see_copper(g, b, rules, keep):
    """Mark not free every track/via/arc of the input whose net is not in keep (inflated by clearance + width/2)."""
    import numpy as np
    from shapely.geometry import LineString, Point
    from shapely import contains_xy
    res, L = g.res, g.L
    H, W = g.free.shape[1:]
    infl = rules["clearance"] + rules["default_width"] / 2
    nm = b["nets"]

    def stamp(geom, mask):
        x0, y0, x1, y1 = geom.bounds
        ia, ib = max(int((x0 - g.x0) / res), 0), min(int((x1 - g.x0) / res) + 2, W)
        ja, jb = max(int((y0 - g.y0) / res), 0), min(int((y1 - g.y0) / res) + 2, H)
        if ia >= ib or ja >= jb:
            return
        X, Y = np.meshgrid(g.x0 + (np.arange(ia, ib) + 0.5) * res, g.y0 + (np.arange(ja, jb) + 0.5) * res)
        hit = contains_xy(geom, X, Y)
        for li in range(L):
            if mask >> li & 1:
                g.free[li, ja:jb, ia:ib] &= ~hit

    n = 0
    for t in b["tracks"]:
        if nm[t[6]] in keep:
            continue
        stamp(LineString([(t[0], t[1]), (t[2], t[3])]).buffer(t[4] / 2 + infl), 1 << t[5])
        n += 1
    for a in b.get("arcs", []):
        if nm[a[2]] in keep:
            continue
        pts = list(zip(a[3][0::2], a[3][1::2]))
        stamp(LineString(pts).buffer(a[1] / 2 + infl), 1 << a[0])
        n += 1
    for v in b["vias"]:
        if nm[v[4]] in keep:
            continue
        stamp(Point(v[0], v[1]).buffer(v[2] / 2 + infl), v[5])
        n += 1
    g.ex, g.ey = g._edge_caps()
    g._via_caps()
    return n


def fit_test(inp, cell):
    """Designer's own copper of the 24 nets onto the copper-aware grid: lanes used per cell edge vs capacity."""
    import numpy as np
    from router.core import plan as P
    A = P._autopsy()
    b = A.parse_board(Path(inp))
    rules = A.board_rules(inp)
    cj = json.load(open(H_DIR / "copy.json"))
    keep = set(cj["swap_nets"]) | set(cj["dropped_nets"])
    g = P.Grid(b, rules, cell=cell, util=None)
    see_copper(g, b, rules, keep)
    d = P.load_designer(A, ROOT / "runs/fixtures/P8000/raw.kicad_pcb", ROOT / "runs/builder/e235/tmp")
    ux, uy = np.zeros_like(g.ex), np.zeros_like(g.ey)
    for t in d["tracks"]:
        if d["nets"][t[6]] not in keep:
            continue
        x1, y1, x2, y2, li = t[0], t[1], t[2], t[3], t[5]
        for vert in (True, False):
            if vert:
                ax, ay, bx, by, u, org, org2, n2, n1 = x1, y1, x2, y2, ux, g.x0, g.y0, g.ny, g.nx - 1
            else:
                ax, ay, bx, by, u, org, org2, n2, n1 = y1, x1, y2, x2, uy, g.y0, g.x0, g.nx, g.ny - 1
            lo, hi = sorted((ax, bx))
            if bx == ax:
                continue
            for i in range(max(int((lo - org) / cell), 0), min(int((hi - org) / cell), n1)):
                c = org + (i + 1) * cell
                if not (lo < c <= hi):
                    continue
                o = ay + (by - ay) * (c - ax) / (bx - ax)
                jj = int((o - org2) / cell)
                if 0 <= jj < n2:
                    if vert:
                        u[li, jj, i] += 1
                    else:
                        u[li, i, jj] += 1
    return dict(cell=cell, edges_used=int((ux > 0).sum() + (uy > 0).sum()),
                overused_edges=int((ux > g.ex).sum() + (uy > g.ey).sum()),
                overuse_lanes=int((ux - g.ex).clip(0).sum() + (uy - g.ey).clip(0).sum()),
                zero_cap_used=int(((ux > 0) & (g.ex == 0)).sum() + ((uy > 0) & (g.ey == 0)).sum()))


def plan_region('''
s = s.replace('def plan_region(', NEW, 1)
s = s.replace('    r = lay(out)', '''    if "--fit" in sys.argv:
        for c in (2.5, 1.25):
            print(json.dumps(fit_test(H_DIR / "input.kicad_pcb", c)), flush=True)
        return
    r = lay(out)''')
open(p, 'w').write(s)
