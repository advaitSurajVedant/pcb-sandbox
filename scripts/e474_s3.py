"""E474 s3: clean oracle. Designer fans FIXED (cut copper, E473 chain walk), lane ends = each fan end per pin, lane layer = fan-end layer (designer).
usage: e474_s3.py 1|2|3   (1 sub-ribbon block per fan-end-layer group; 2 per-wire A* with hug bonus; 3 per-wire A* plain)
Gate = s1 true-pad gate. No router change, no job."""
import os, sys
ROW3 = sys.argv[1]; os.environ["E474_ROW3"] = ROW3
MODE = "designer"
os.environ["E472_PADM"] = "box"; os.environ.setdefault("E472_ROW", "b"); os.environ["E472_DIAG"] = "1"
src = open("scripts/e472_s2.py").read()
a_ = src.index("pieces, vias, report = [], [], []\nt_all")
b_ = src.index("# ------- joint fans")
INJ = open("scripts/e473_inject.py").read()
CUT = open("scripts/e474_cut.py").read()
INJ = INJ.replace("FANINFO = []", CUT + "\nFANINFO = []", 1)
old = '_SRCFILE = DES if SRC_ == "designer" else "runs/builder/e472/s2_b/lay.kicad_pcb"'
assert old in INJ
INJ = INJ.replace(old, '_SRCFILE = DES if K_ == "designer" else "runs/builder/e472/s2_b/lay.kicad_pcb"')
DRV = """
K_ = "designer"
exec(INJ_, globals())
"""
LANES = open("scripts/e474_s3_lanes.py").read()
src = src[:a_] + "INJ_ = %r\n" % INJ + DRV + "\n" + LANES + "\n" + src[b_:]
src = src.replace('"runs/builder/e472/s2_%s/" % ROW', '"runs/builder/e474/s3/row%s/"' % ROW3)
src = src.replace('exec(open("scripts/_e472_diag.py").read(), globals())', 'pass')
assert "exec(TAIL, globals())" in src
src = src.replace("exec(TAIL, globals())", open("scripts/e474_padtrue.py").read() + "\nexec(TAIL, globals())", 1)
os.makedirs("runs/builder/e474/s3/row" + ROW3, exist_ok=True)
exec(compile(src, "e474s3_patched", "exec"), {"__name__": "__main__"})
