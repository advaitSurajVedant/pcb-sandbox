import sys
sys.path.insert(0,'.')
from eval import budget as B
for n in ["P8000_WDC_Emulator_P8000_WDC_Emulator","srambo_1_srambo_1","tiny-8088_Computer","kitspace_Control_20Board"]:
    f="pcbench__"+n
    print(n, B.for_board("dev-v2-rs2", f)["required"])
