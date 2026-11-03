p = "router/fr_keepout/chain_trunk.py"
L = open(p).read().split("\n")
blk = open("scripts/e322_block.py").read().rstrip("\n").split("\n")
# lines 232..297 (1-based) replaced
assert L[231].strip().startswith("laid_now"), L[231]
assert L[296].strip().startswith("nets_full += 1"), L[296]
L[231:297] = blk
s = "\n".join(L)
s = s.replace("lid=lid, tracks=tracks, reached=reached_pins)", "lid=lid, tracks=tracks, reached=reached_pins, **passes_info)")
s = s.replace("PLACED = {", "import os\nNPASS = int(os.environ.get('NPASS', '30'))\nLAYERS = os.environ.get('LAYERS', 'B.Cu,F.Cu').split(',')\nPLACED = {", 1)
s = s.replace('for lname, lid in (("B.Cu", pcbnew.B_Cu), ("F.Cu", pcbnew.F_Cu)):', 'for lname, lid in [x for x in (("B.Cu", pcbnew.B_Cu), ("F.Cu", pcbnew.F_Cu)) if x[0] in LAYERS]:')
open(p, "w").write(s)
