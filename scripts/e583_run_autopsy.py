import json,sys,subprocess
from pathlib import Path
B=["bobc_matrix_clock","OpenHardwareExG_Shield_OpenHardwareExG_Shield","kitspace_120-channel-test-board"]
for b in B:
    for tag,root in (("ours","runs/e581/out/r1"),("des","runs/e580/out/r1")):
        d=Path(root)/b
        out=Path("runs/e583")/f"{tag}_{b}.json"
        r=subprocess.run(["uv","run","python","tools/autopsy.py","board",str(d/"routed.kicad_pcb"),"--input",str(d/"placed.kicad_pcb"),"--json",str(out)],capture_output=True,text=True)
        print(tag,b,r.returncode,r.stdout[-150:].replace("\n"," "),r.stderr[-150:])
