"""E473 s1: copper of the bundle nets from a board file (E473_SRC=designer|rowb) through the E472 s2 gate + pin-fan shape.
Patches scripts/e472_s2.py: the lay loop is replaced by loading segments/vias, tagging each net's fan (chain from the pad until the wire runs
parallel to a neighbour at ribbon pitch) as 'pin' pieces and the rest as lane pieces. No router change, no job."""
import os, sys
SRC = sys.argv[1] if len(sys.argv) > 1 else "designer"          # designer | rowb
if len(sys.argv) > 2: os.environ["E472_PADM"] = sys.argv[2]     # box | euclid
os.environ.setdefault("E472_ROW", "b")
src = open("scripts/e472_s2.py").read()
a_ = src.index("pieces, vias, report = [], [], []\nt_all")
b_ = src.index("# ------- joint fans")
INJ = open("scripts/e473_inject.py").read()
src = src[:a_] + INJ + "\n" + src[b_:]
src = src.replace('"runs/builder/e472/s2_%s/" % ROW', '"runs/builder/e473/%s_%s/" % (SRC_, os.environ.get("E472_PADM", "box"))')
src = src.replace('S = open("scripts/e470_s2.py")', 'SRC_ = %r\nS = open("scripts/e470_s2.py")' % SRC, 1)
src = src.replace('exec(open("scripts/_e472_diag.py").read(), globals())', 'pass')
exec(compile(src, "e473_patched", "exec"), {"__name__": "__main__"})
