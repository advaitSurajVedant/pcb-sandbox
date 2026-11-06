import json
a=json.load(open("runs/builder/e394/s2/autopsy-karabas.json"))
t=json.load(open("data/trunks-v62/c82febb9497cd46e.json"))
s=t["segments"]; print(type(s).__name__,len(s), s[0] if isinstance(s,list) else list(s)[:2])
nets=set()
for x in (s if isinstance(s,list) else []):
    if isinstance(x,dict): nets.add(x.get("net"))
print(len(nets))
n=0
for o in a["list"]:
    if o["class"]!="wires": print("NON-WIRES",o["net"],o["class"]); continue
    bl=o["blockers"]; tb=[b for b in bl if b in nets]
    n+= bool(tb)
    print(o["net"],"own_trunk" if o["net"] in nets else "-", f"{len(tb)}/{len(bl)} trunk blockers", tb[:4])
print("with trunk blocker",n)
