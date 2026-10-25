from pathlib import Path
p = Path("router/fr_keepout/__main__.py"); t = p.read_text()
a = "    if TIME_SHARES:\n        print('time shares: %s' % shares.apply(budget_s), file=sys.stderr, flush=True)\n"
d = '    """v40\'s route; with --bundle-finish (E066) the bundle finisher acts last on a board that still has opens."""\n'
assert a + d in t
t = t.replace(a + d, d + a)
p.write_text(t)
