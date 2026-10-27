import sys, math
sys.path.insert(0, "."); sys.path.insert(0, "tools")
from router.fr_keepout import e177
import autopsy as A
d = "runs/builder/e177/e177m/pcbench__kitspace_120-channel-test-board"
bi, ch = e177.picks(d + "/input.kicad_pcb", "model")
_, st = e177.lay('(via "Via[0-1]_600:300_um")(wiring)', bi, ch, 0.2)
rb = A.parse_board(d + "/routed.kicad_pcb")
n = 0
for v in st["vias"]:
    s = v["at"]
    ds = sorted(math.hypot(x[0] - s[0], x[1] - s[1]) for x in rb["vias"])
    same = [round(math.hypot(x[0] - s[0], x[1] - s[1]), 2) for x in rb["vias"] if rb["nets"][x[4]] == v["net"]]
    n += ds[0] < 0.3
print("vias within 0.3 of spot:", n, "of", len(st["vias"]), "nearest ex:", [round(x, 2) for x in ds[:3]], "same-net:", sorted(same)[:3])
