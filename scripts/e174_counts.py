import subprocess, json, glob, os
b="runs/e143/e161/pcbench__kitspace_120-channel-test-board"
for f in sorted(glob.glob(b+"/e161-plan/stages/*.kicad_pcb")):
    r=subprocess.run(["uv","run","python","tools/autopsy.py","partial",f,"--input",b+"/input.kicad_pcb"],capture_output=True,text=True)
    try:
        d=json.loads(r.stdout.strip().splitlines()[-1]); print(os.path.basename(f),d["connections"],d["done"],d["live"],d["dead"])
    except Exception as e: print(os.path.basename(f),"ERR",r.stderr[-150:])
