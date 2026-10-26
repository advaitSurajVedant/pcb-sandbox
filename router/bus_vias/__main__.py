"""python3 -m router.bus_vias <input.kicad_pcb> <output.kicad_pcb> [budget_s] [seed]   (E121 version)

Our bus core with every sealed pad's in-pad via placed first (PCB_E121, no designer file), then Router v40 finishes the
board. The core's time and the hand-off share budget_s (bundle_core: core at most 25 %, hand-off gets the rest).
A board with no ribbon/bus gets no core copper, so the hand-off is plain Router v40."""
import os
import subprocess
import sys

ENV = dict(PCB_E091="1", PCB_E096="1", PCB_E119="1", PCB_E121="1", PCB_CORE_EXP_MULT="16")


def main(argv):
    env = dict(os.environ, **ENV)
    env.pop("PCB_E119_DES", None)  # never a designer file
    env.pop("DISPLAY", None)
    r = subprocess.run(["/usr/bin/python3", "-m", "router.bundle_core"] + argv[1:5], env=env)
    return r.returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv))
