import json,subprocess,collections,os,sys
d="runs/e143/e148/pcbench__kitspace_PSLab"
out="runs/builder/e148/psl_drc.json"
os.makedirs("runs/builder/e148",exist_ok=True)
subprocess.run(["tools/kicad-cli","pcb","drc","--format","json","-o",out,d+"/routed.kicad_pcb"],capture_output=True)
j=json.load(open(out))
print(collections.Counter(v["type"] for v in j["violations"]))
r=subprocess.run(["python3","tools/autopsy.py","partial",d+"/routed.kicad_pcb","--input",d+"/input.kicad_pcb"],capture_output=True,text=True)
print(r.stdout[:300])
