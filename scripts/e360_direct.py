"""Run one lay arm directly with stderr kept: python3 scripts/e360_direct.py <board> <arm> <laycap> <timeout> -> runs/builder/e360/direct/<board>-<arm>.err"""
import os, sys, subprocess, shutil
from pathlib import Path
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
os.environ["E360_LAYCAP"] = sys.argv[3]
import router.e360_lay  # noqa: sets arms
from router import e338_lay_search as m
from router import e335_lay_search as e5
board, arm, cap, to = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
a = e5.ap()
src, inp = e5.board_paths(board)
des = a._designer(R, "pcbench__" + board) or a._designer(R, board)
wd = R / "runs/builder/e360/direct" / (board + "-" + arm)
wd.mkdir(parents=True, exist_ok=True)
for f in wd.iterdir():
    f.unlink()
shutil.copy(inp, wd / "input.kicad_pcb")
for x in ("kicad_pro", "kicad_dru"):
    if (src / ("input." + x)).exists():
        shutil.copy(src / ("input." + x), wd / ("input." + x))
env = dict(os.environ, E318_SHORT="1", E337_DES=str(des), **m.ARMS[arm])
try:
    with open(wd / "lay.json", "w") as fo, open(wd / "err.txt", "w") as fe:
        subprocess.run(["/usr/bin/python3", "-m", "router.fr_keepout.lane_ribbon_lay", str(wd / "input.kicad_pcb"), str(wd / "lay.kicad_pcb")],
                       cwd=R, env=env, stdout=fo, stderr=fe, timeout=to)
except subprocess.TimeoutExpired:
    print("timeout")
print(open(wd / "err.txt").read()[-1500:])
