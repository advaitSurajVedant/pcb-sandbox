from pathlib import Path
p = Path("router/search/place_search.py")
s = p.read_text()
def rep(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)
rep("""           pair: bool = True, p0_fn=None) -> dict:""", """           pair: bool = True, p0_fn=None, copper_contact: bool = False) -> dict:""")
rep("""    p0 = p0_fn or (lambda p: p0_ok(inp, p, fixed))
""", """    p0 = p0_fn or (lambda p: p0_ok(inp, p, fixed))
    cc = ("--copper-contact",) if copper_contact else ()   # v3: the placer switch, on every state's command
""")
rep("""    log = {"router": "joint-search", "version": 2, "mode": "place", "pair": bool(pair), "budget_s": budget_s,
           "trials": []}""", """    log = {"router": "joint-search", "version": 3 if copper_contact else 2, "mode": "place", "pair": bool(pair),
           "copper_contact": bool(copper_contact), "budget_s": budget_s, "trials": []}""")
rep("""wd / "s0" / "placer.log", limit(), ()):""", """wd / "s0" / "placer.log", limit(), cc):""")
rep("""d / "placer.log", limit(), extra):""", """d / "placer.log", limit(), (*extra, *cc)):""")
rep("""    ap.add_argument("--pair", type=int""", """    ap.add_argument("--copper-contact", action="store_true",
                    help="v3: every state's placer command carries --copper-contact (default off = v2)")
    ap.add_argument("--pair", type=int""")
rep("""a.work, pair=bool(a.pair))""", """a.work, pair=bool(a.pair), copper_contact=a.copper_contact)""")
p.write_text(s)
