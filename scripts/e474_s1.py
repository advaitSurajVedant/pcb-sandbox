"""E474 s1: designer copper (cut to the bundle span) and two dry hybrids through the E472 gate with true pad shapes.
usage: e474_s1.py designer|rowb|hybA|hybB   (hybA = designer fans + row b lanes; hybB = row b fans + designer lanes; piece swap, no re-search)
No router change, no job."""
import os, sys
MODE = sys.argv[1]
os.environ["E472_PADM"] = "box"; os.environ.setdefault("E472_ROW", "b")
src = open("scripts/e472_s2.py").read()
a_ = src.index("pieces, vias, report = [], [], []\nt_all")
b_ = src.index("# ------- joint fans")
INJ = open("scripts/e473_inject.py").read()
CUT = open("scripts/e474_cut.py").read()
assert "FANINFO = []" in INJ
INJ = INJ.replace("FANINFO = []", CUT + "\nFANINFO = []", 1)
old = '_SRCFILE = DES if SRC_ == "designer" else "runs/builder/e472/s2_b/lay.kicad_pcb"'
assert old in INJ
INJ = INJ.replace(old, '_SRCFILE = DES if K_ == "designer" else "runs/builder/e472/s2_b/lay.kicad_pcb"')
FS, LS = {"designer": ("designer", "designer"), "rowb": ("rowb", "rowb"), "hybA": ("designer", "rowb"), "hybB": ("rowb", "designer")}[MODE]
DRV = """
_runs = {}
for K_ in sorted({FS, LS}):
    exec(INJ_, globals())
    _runs[K_] = (list(pieces), list(vias), list(FANINFO))
pieces = [q for q in _runs[FS][0] if q["pin"] is not None] + [q for q in _runs[LS][0] if q["pin"] is None]
vias = [v for v in _runs[FS][1] if v.get("pin") is not None and not v.get("lane")] + [v for v in _runs[LS][1] if v.get("pin") is None or v.get("lane")]
""".replace("{FS, LS}", repr({FS, LS})).replace("[FS]", "[%r]" % FS).replace("[LS]", "[%r]" % LS)
src = src[:a_] + "INJ_ = %r\n" % INJ + DRV + "\n" + src[b_:]
src = src.replace('"runs/builder/e472/s2_%s/" % ROW', '"runs/builder/e474/s1/%s/"' % MODE)
src = src.replace('exec(open("scripts/_e472_diag.py").read(), globals())', 'pass')
assert "exec(TAIL, globals())" in src
src = src.replace("exec(TAIL, globals())", open("scripts/e474_padtrue.py").read() + "\nexec(TAIL, globals())", 1)
os.makedirs("runs/builder/e474/s1/" + MODE, exist_ok=True)
exec(compile(src, "e474_patched", "exec"), {"__name__": "__main__"})
