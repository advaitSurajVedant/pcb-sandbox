import sys, pathlib
sys.path.insert(0, "/home/advait/pcb-sandbox")
from eval import kicad_py
w = pathlib.Path(sys.argv[1])
out = pathlib.Path(sys.argv[2])
res = kicad_py.run("import-ses", w / "input.kicad_pcb", w / "board.ses", out)
print({k: v for k, v in res.items()})
