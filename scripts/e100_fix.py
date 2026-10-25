import os
R = "/home/advait/pcb-sandbox/"
for b in ("bobc_matrix_clock", "clock_cb2", "kitspace_120-channel-test-board"):
    a = R + "runs/builder/e100/" + b + "/on"
    if os.path.isdir(a):
        os.rename(a, R + "runs/builder/e100/" + b + "/won")
p = R + "scripts/e100_dry.py"
t = open(p).read().replace('d = f"{O}{b}/on"', 'd = f"{O}{b}/won"').replace("/on/core.log", "/won/core.log")
open(p, "w").write(t)
