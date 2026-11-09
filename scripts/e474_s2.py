"""E474 s2: lane layer per wire. usage: e474_s2.py oracle|own  (oracle: designer lane layer per net; own: runs/builder/e474/s2/own_layers.json)
Sub-ribbons per layer; fans = E472 row b joint fans. Same gate as e474_s1 (true pads, clearance 0.2). No router change, no job."""
import os, sys, json
MODE = sys.argv[1]
os.environ["E472_PADM"] = "box"; os.environ.setdefault("E472_ROW", "b"); os.environ["E472_DIAG"] = "1"
src = open("scripts/e472_s2.py").read()
a_ = src.index("pieces, vias, report = [], [], []\nt_all")
b_ = src.index("# ------- joint fans")
NEW = open("scripts/e474_s2_loop.py").read()
src = src[:a_] + NEW + src[b_:]
src = src.replace('"runs/builder/e472/s2_%s/" % ROW', '"runs/builder/e474/s2/%s/"' % MODE)
src = src.replace('exec(open("scripts/_e472_diag.py").read(), globals())', 'pass')
assert "exec(TAIL, globals())" in src
src = src.replace("exec(TAIL, globals())", open("scripts/e474_padtrue.py").read() + "\nexec(TAIL, globals())", 1)
os.makedirs("runs/builder/e474/s2/" + MODE, exist_ok=True)
exec(compile(src, "e474s2_patched", "exec"), {"__name__": "__main__", "MODE": MODE, "sys": sys})
