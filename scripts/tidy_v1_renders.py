import subprocess
from pathlib import Path

OUT = Path("runs/builder/tidy-small-v1/step4")
ON = Path("runs/builder/tidy-small-v1/step7/on")
for b in ["ESPLux_Board", "kitspace_PIS"]:
    for side, src in (("designer", Path("runs/builder/pcb-7rus/designer") / f"pcbench__{b}.kicad_pcb"),
                      ("on", ON / b / "routed.kicad_pcb")):
        r = subprocess.run(["tools/kicad-cli", "pcb", "export", "svg", "--layers", "F.Cu,B.Cu,Edge.Cuts",
                            "-o", str(OUT / f"{b}_{side}.svg"), str(src)], capture_output=True, text=True)
        print(b, side, r.returncode)
