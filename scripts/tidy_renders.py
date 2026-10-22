import subprocess
from pathlib import Path

OUT = Path("runs/builder/pcb-7rus")
RUN = Path("runs/eval/fr-keepout@v34-e10-r1/dev-v2-rs2")
for b in ["kitspace_PIS", "RASPMINI_RASPmini", "mearm-base-pcb_ServoPCB"]:
    for side, src in (("designer", OUT / "designer" / f"pcbench__{b}.kicad_pcb"),
                      ("ours", RUN / f"pcbench__{b}" / "s0" / "routed.kicad_pcb")):
        r = subprocess.run(["tools/kicad-cli", "pcb", "export", "svg", "--layers", "F.Cu,B.Cu,Edge.Cuts",
                            "-o", str(OUT / f"{b}_{side}.svg"), str(src)], capture_output=True, text=True)
        print(b, side, r.returncode)
