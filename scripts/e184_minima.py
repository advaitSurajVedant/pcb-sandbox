import sys, json
from pathlib import Path
sys.path.insert(0, "."); 
from router.fr_keepout import keepout
D = Path.home()/"pcb-data/pcbench"
for n in ["oskirby_logicbone","MonApollo_analog-board","KiCad-Library_Teensy_test_layout","mini_mass_prog_bench_prog_rig","perfplusplus_Ard-perf","dorkyboard_keyboard"]:
    p = D/n/"unrouted.kicad_pro"
    print(n, p.exists(), keepout.board_minima(p) if p.exists() else "-")
