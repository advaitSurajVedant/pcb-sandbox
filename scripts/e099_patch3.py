from pathlib import Path
p = Path("router/fr_keepout/__main__.py"); t = p.read_text()
def sub(o, n):
    global t
    assert t.count(o) == 1, o
    t = t.replace(o, n)
sub("from router.fr_keepout import rules as board_rules,", "from router.fr_keepout import shares, rules as board_rules,")
sub("def route(inp, out, budget_s: float, seed: int = 0) -> dict:\n", "TIME_SHARES = False  # E099 (v49): `--time-shares` makes the fixed limits shares of the budget (shares.py)\n\n\ndef route(inp, out, budget_s: float, seed: int = 0) -> dict:\n    if TIME_SHARES:\n        print('time shares: %s' % shares.apply(budget_s), file=sys.stderr, flush=True)\n")
sub("time.monotonic() + GRID_RIPUP_S)", "time.monotonic() + (shares.share(GRID_RIPUP_S, budget_s) if shares.ENABLED else GRID_RIPUP_S))")
sub('    if "--board-rules" in a:\n', '    if "--time-shares" in a:\n        a.remove("--time-shares")\n        TIME_SHARES = True\n    if "--board-rules" in a:\n')
p.write_text(t)
