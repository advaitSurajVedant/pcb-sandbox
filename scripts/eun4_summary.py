import json, glob
from collections import Counter
r=[json.load(open(f)) for f in glob.glob("runs/builder/pcb-eun4/*/*.json")]
for s in ("dev-v2","place-v2"):
    x=[a for a in r if a["suite"]==s]
    print(s,len(x),"boards; with groups",sum(1 for a in x if a["groups"]),"; groups",sum(len(a["groups"]) for a in x),
          "; sbs_mm",round(sum(a["side_by_side_mm"] for a in x)),"; via clusters",sum(len(a["via_clusters"]) for a in x),
          "; conns",sum(a["connections"] for a in x), Counter(a["clearance_src"] for a in x))
rk=json.load(open("runs/builder/pcb-eun4/ranking.json"))
for k in rk[:10]: print(k["rank"],k["board"],k["side_by_side_mm"],k["groups"],k["pads"])
