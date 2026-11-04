import sys
sys.argv = sys.argv[:1]
src = open("scripts/e325_check.py").read().split("res = kicad_py")[0]
exec(src)
count("runs/builder/e325/imp.kicad_pcb", "legalize")
