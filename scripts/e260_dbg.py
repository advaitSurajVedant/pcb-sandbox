import sys, json, pathlib
sys.path.insert(0, ".")
from router.fr_keepout import local_fill as lf
wd = sys.argv[1]
s = lf.score(pathlib.Path(wd + "/routed.kicad_pcb"), pathlib.Path(wd + "/input.kicad_pcb"))
for c in s[0]:
    print(c[0], c[3], c[4])
