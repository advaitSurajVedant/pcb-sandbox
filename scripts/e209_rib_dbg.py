"""run the ribbon laying with ribpath debug on; prints find lines"""
import runpy
import sys

sys.path.insert(0, "router/core")
import ribpath

ribpath.DEBUG = True
D = "runs/builder/e209/pcbench__karabas-nano_karabas-nano-revB"
sys.argv = ["ribbons.py", "runs/builder/e209/rib/input.kicad_pcb", D + "/plan.json",
            "runs/builder/e209/fast/out.kicad_pcb", "runs/builder/e209/fast/rep.json"]
runpy.run_path("router/core/ribbons.py", run_name="__main__")
