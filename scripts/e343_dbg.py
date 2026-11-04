import sys, os, subprocess
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from router import e338_lay_search as m
n, arm = sys.argv[1], sys.argv[2]
a = m.e5.ap()
des = a._designer(m.ROOT, "pcbench__" + n) or a._designer(m.ROOT, n)
wd = m.ROOT / "runs/builder/e343/work" / n / arm
env = dict(os.environ, E318_SHORT="1", E337_DES=str(des), E338_EXACT="1", E340_LOG="1", E340_ARM="R", E343_PADFIX="1")
r = subprocess.run(["/usr/bin/python3", "-m", "router.fr_keepout.lane_ribbon_lay", str(wd / "input.kicad_pcb"), os.environ["TMPDIR"] + "/o.kicad_pcb"], cwd=m.ROOT, env=env, capture_output=True, text=True)
print(r.stderr[-800:])
