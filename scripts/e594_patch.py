p = "tests/test_bigfirst_any.py"
s = open(p).read()
s = s.replace('parts.append(part("H%d" % k, own + links, (-3, -3, 3, 3)))', 'parts.append(part("H%d" % k, own + links, (-3, -3, 3, 3), 12 - 10 - len(links)))   # same footprint: 12 pads')
open(p, "w").write(s)
