import json,glob,re
bs=["P8000_WDC","Aleste","ponchoeduciaaiot","Balthazar"]
out={}
for f in sorted(glob.glob("runs/autopsy/fr-keepout@v63-e14-c*/*/pcbench__*.json")):
    if not any(b in f for b in bs): continue
    a=json.load(open(f)); k=f.split("/")[2][-2:]+" "+f.split("pcbench__")[1][:20]
    out[k]=a["opens"]
print(json.dumps(out,indent=0))
json.dump(out,open("runs/builder/e429/gate_base.json","w"),indent=1)
