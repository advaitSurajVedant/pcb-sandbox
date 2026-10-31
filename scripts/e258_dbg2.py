import sys
sys.path.insert(0, "/home/advait/pcb-sandbox/scripts")
import e258_build as eb
p = eb.RUN / "pcbench__srambo_1_srambo_1/s0/input.kicad_pcb"
bi = eb.ap.parse_board(p)
for q in bi["pads"]:
    if abs(q[0] - 81.55) < 0.4 and abs(q[1] - 67.55) < 0.4:
        print(q, bi["nets"][q[7]])
