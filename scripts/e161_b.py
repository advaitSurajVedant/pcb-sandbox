import sys;sys.path.insert(0,'.')
from eval import budget
for n in ("kitspace_PSLab","kitspace_120-channel-test-board"):
    print(budget.for_board("dev-v2-rs2","pcbench__"+n))
