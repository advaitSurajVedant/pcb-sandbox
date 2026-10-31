import sys; sys.path.insert(0, ".")
from eval import budget
for b in ("pcbench__karabas-nano_karabas-nano-revB","pcbench__srambo_1_srambo_1","pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator"):
    print(b[8:20], budget.for_board("dev-v2-rs2", b)["required"])
