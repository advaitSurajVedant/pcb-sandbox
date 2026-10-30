p = 'router/fr_keepout/neck_walled.py'
s = open(p).read()
s = s.replace("    pads = geom.pads(tree)\n", "    nm = {}\n    for n in sexpr.children(tree, 'net'):\n        if len(n) > 2 and not isinstance(n[1], list):\n            try:\n                nm[int(float(n[1]))] = str(n[2])\n            except ValueError:\n                pass\n    pads = geom.pads(tree, nm)\n")
open(p, 'w').write(s)
