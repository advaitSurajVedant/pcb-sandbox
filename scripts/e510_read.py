import json,subprocess,sys,glob,re
from pathlib import Path
R=Path("runs/builder/e510/c1/work")
out={}
for d in sorted(R.iterdir()):
    arm,s,b=re.match(r"(\w+)-s(\d)-(.*)",d.name).groups()
    f=d/"routed.kicad_pcb"
    if not f.exists(): continue
    des=None
    for c in glob.glob("data/**/%s*"%b.replace("pcbench__",""),recursive=True): pass
    j=d/"b.json"
    cmd=["uv","run","python","tools/autopsy.py","bundles",str(d/"input.kicad_pcb"),"--routed",str(f),"--json",str(j)]
    subprocess.run(cmd,capture_output=True)
    out[d.name]=str(j)
print(len(out))
