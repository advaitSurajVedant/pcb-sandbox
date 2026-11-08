p = "router/e434_finisher.py"
s = open(p).read()
s = s.replace("conns = fallback.connections_pos(rep)\nrows = []",
              "if os.environ.get('ROWS'):\n    _a, _b = map(int, os.environ['ROWS'].split(':')); want = want[_a:_b]\nconns = fallback.connections_pos(rep)\nrows = []", 1)
s = s.replace('W / "res.json"', 'W / ("res%s.json" % os.environ.get("ROWS", "").replace(":", "_"))')
open(p, "w").write(s)
