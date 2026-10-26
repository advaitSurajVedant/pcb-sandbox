import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eval import budget
for n in ("kitspace_PSLab", "karabas-nano_karabas-nano-revB", "kitspace_120-channel-test-board"):
    print(n, budget.for_board("dev-v2-rs2", "pcbench__" + n)["route_s"])
