p = 'router/fr_keepout/neck_walled.py'
s = open(p).read()
s = s.replace("    pads = geom.pads(tree)\n", "    tree = [tree[0]] + [(['footprint'] + n[1:]) if isinstance(n, list) and sexpr.head(n) == 'module' else n for n in tree[1:]]\n    pads = geom.pads(tree)\n")
s = s.replace("    pieces, pos = [], 0\n", "    pieces = []\n")
open(p, 'w').write(s)
p = 'scripts/e231_static.py'
s = open(p).read()
s = s.replace("next((p for p in R.iterdir() if p.name == n or p.name.startswith(n)), None)", "(R / n if (R / n).exists() else next((p for p in R.iterdir() if p.name.startswith(n)), None))")
open(p, 'w').write(s)
