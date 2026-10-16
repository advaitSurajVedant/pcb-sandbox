"""One-off patch for joint-search-v4 (pcb-9tv1 step 2): loop.value returns legal_path; place_search gets --v4."""
from pathlib import Path

p = Path("router/search/loop.py")
s = p.read_text()
s = s.replace("""        p = metrics._write(legal, work / f"v{rounds}.kicad_pcb")
""", """        p = metrics._write(legal, work / f"v{rounds}.kicad_pcb")
        cur = p
""", 1)
s = s.replace('"rounds": rounds, "report": r["report"], "tree": tree,',
              '"rounds": rounds, "report": r["report"], "tree": tree, "legal_path": str(cur),', 1)
p.write_text(s)

p = Path("router/search/place_search.py")
s = p.read_text()
s = s.replace('''def _complete(v) -> bool:''', '''def required_value(inp: Path):
    """v4: value_fn over the designer's required joins (e9): (shorts, required joins open, counted errors) of the
    legal copper. None if the input has no required list (then the v2 value is used)."""
    from eval import connectivity
    req = connectivity.required_of(inp)
    if req is None:
        return None

    def fn(routed: Path, placed: Path, deadline: float):
        from router.search import loop
        wd = Path(routed).parent / "val4"
        wd.mkdir(exist_ok=True)
        v = loop.value(Path(routed), Path(placed), wd, deadline)
        sc = connectivity.score(req, connectivity.clusters(Path(v["legal_path"])))
        return (v["shorts"], sc["required_suite_nets"] - sc["made"], v["errors"])
    return fn


def _complete(v) -> bool:''', 1)
s = s.replace("pair: bool = True, p0_fn=None, copper_contact: bool = False) -> dict:",
              "pair: bool = True, p0_fn=None, copper_contact: bool = False, v4: bool = False) -> dict:", 1)
s = s.replace('''    cc = ("--copper-contact",) if copper_contact else ()''', '''    if v4:   # joint-search-v4: value over the required joins; variants best first (spread3, spread0, icm4)
        value_fn = value_fn or required_value(inp)
    settings = [("spread3", 3.0, ()), ("spread0", 0.0, ()), ICM4] if v4 else SETTINGS
    cc = ("--copper-contact",) if copper_contact else ()''', 1)
s = s.replace('"version": 3 if copper_contact else 2,', '"version": 4 if v4 else (3 if copper_contact else 2),', 1)
s = s.replace("rest = list(SETTINGS)", "rest = list(settings)", 1)
s = s.replace('''    a = ap.parse_args(argv)
    log = search(a.input, a.fixed, a.out, a.budget_s, a.work, pair=bool(a.pair), copper_contact=a.copper_contact)''',
              '''    ap.add_argument("--v4", action="store_true", help="v4: value over required joins; variants spread3, spread0, icm4")
    a = ap.parse_args(argv)
    log = search(a.input, a.fixed, a.out, a.budget_s, a.work, pair=bool(a.pair), copper_contact=a.copper_contact,
                 v4=a.v4)''', 1)
p.write_text(s)
