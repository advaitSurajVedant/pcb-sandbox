from pathlib import Path
p = Path("router/fr_keepout/lane_ribbon.py"); s = p.read_text()
s = s.replace('''TOKS: dict = {}  # lane index''', '''UNGATED: list = []  # E308: lanes laid on ribbon.kicad_pcb but left out of the export (gate or room drop)
ARM = os.environ.get("E308_ARM", "")  # E308: "A" exports UNGATED lanes whole as fixed wire; "B" takes their copper off the board
TOKS: dict = {}  # lane index''', 1)
s = s.replace('''        res["lanes"] = [l for l in res["lanes"] if l["net"] in marked]
''', '''        UNGATED.extend(l for l in res["lanes"] if l["net"] not in marked)
        res["lanes"] = [l for l in res["lanes"] if l["net"] in marked]
''', 1)
s = s.replace('''            drop = set(rep["dropped"])
''', '''            drop = set(rep["dropped"])
            UNGATED.extend(l for i, l in enumerate(res["lanes"]) if i in drop)
''', 1)
s = s.replace('''        for ln in lanes:
            tok = toks.get(ln["net"])
            if ln in good or''', '''        for ln in lanes + (UNGATED if ARM == "A" else []):
            tok = toks.get(ln["net"])
            if ln in good or''', 1)
s = s.replace('''def _trim(pts: list, d: float):''', '''def strip_ungated(work: Path) -> int:
    """E308 arm B: take the copper of UNGATED lanes off ribbon.kicad_pcb (before merge_back). -> segments removed."""
    import math
    p = work / "ribbon.kicad_pcb"
    t = p.read_text()
    ids = {name: n for n, name in re.findall(r'\\(net (\\d+) "([^"]*)"\\)', t)}
    by: dict = {}
    for ln in UNGATED:
        by.setdefault((ids.get(ln["net"]), ln["layer"]), []).append(ln["pts"])

    def on(pt, polys):
        for pts in polys:
            for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
                dx, dy = x2 - x1, y2 - y1
                L = dx * dx + dy * dy
                f = 0 if L == 0 else max(0, min(1, ((pt[0] - x1) * dx + (pt[1] - y1) * dy) / L))
                if math.hypot(pt[0] - x1 - f * dx, pt[1] - y1 - f * dy) < 2e-3:
                    return True
        return False
    n = [0]

    def rep(m):
        b = m.group(0)
        g = re.search(r'\\(start ([-\\d.]+) ([-\\d.]+)\\)\\s*\\(end ([-\\d.]+) ([-\\d.]+)\\)', b)
        ly = re.search(r'\\(layer "([^"]+)"\\)', b); nt = re.search(r'\\(net (\\d+)\\)', b)
        if not (g and ly and nt):
            return b
        polys = by.get((nt.group(1), ly.group(1)))
        if polys and on((float(g.group(1)), float(g.group(2))), polys) and on((float(g.group(3)), float(g.group(4))), polys):
            n[0] += 1
            return ""
        return b
    t = re.sub(r"\\n\\t\\(segment\\n.*?\\n\\t\\)", rep, t, flags=re.S)
    p.write_text(t)
    return n[0]


def export_check(work: Path, dsn_text: str) -> dict:
    """E308: copper mm per net on ribbon.kicad_pcb vs fixed-wire mm in the DSN (RIBD_k counted for its real net). -> summary."""
    import math
    t = (work / "ribbon.kicad_pcb").read_text()
    ids = {n: name for n, name in re.findall(r'\\(net (\\d+) "([^"]*)"\\)', t)}
    board: dict = {}
    for m in re.finditer(r'\\(segment\\s+\\(start ([-\\d.]+) ([-\\d.]+)\\)\\s*\\(end ([-\\d.]+) ([-\\d.]+)\\).*?\\(net (\\d+)\\)', t, flags=re.S):
        nm = ids.get(m.group(5), "")
        board[nm] = board.get(nm, 0) + math.hypot(float(m.group(3)) - float(m.group(1)), float(m.group(4)) - float(m.group(2)))
    k2net = {str(ln["k"]): ln["net"] for ln in APPLIED}
    fix: dict = {}
    for m in re.finditer(r'\\(wire \\(path (\\S+) \\d+\\s+([^)]*)\\)\\(net (\\S+)\\)\\(type fix\\)', dsn_text):
        v = [float(x) / 1000 for x in m.group(2).split()]
        nm = m.group(3).strip('"')
        if nm.startswith("RIBD_"):
            nm = k2net.get(nm[5:], nm)
        fix[nm] = fix.get(nm, 0) + sum(math.hypot(v[i + 2] - v[i], v[i + 3] - v[i + 1]) for i in range(0, len(v) - 2, 2))
    lane_nets = {ln["net"] for ln in APPLIED + UNGATED}
    miss = {n: round(board.get(n, 0) - fix.get(n, 0), 1) for n in lane_nets if board.get(n, 0) - fix.get(n, 0) > 0.5}
    return dict(missing_mm=round(sum(miss.values()), 1), nets=len(miss), top=dict(sorted(miss.items(), key=lambda kv: -kv[1])[:6]))


def _trim(pts: list, d: float):''', 1)
p.write_text(s)
q = Path("router/fr_keepout/__main__.py"); u = q.read_text()
u = u.replace('''    dsn.write_text(text)
    info["minima"] = minima''', '''    dsn.write_text(text)
    if rb_info and rb_info.get("applied") and ribbon.LANE and os.environ.get("E308_ARM"):  # E308: copper on the board vs copper in the DSN
        from router.fr_keepout import lane_ribbon as _l308
        if _l308.ARM == "B":
            rb_info["stripped_ungated"] = _l308.strip_ungated(work)
        rb_info["export_check"] = _l308.export_check(work, text)
        print("E308 export check", rb_info["export_check"], flush=True)
    info["minima"] = minima''', 1)
q.write_text(u)
