import json,sys,collections,glob
T=sys.argv[1]
tot=collections.Counter(); objs=collections.Counter(); rej=0
for b in ["PSLab","karabas-nano","P8000"]:
    r=json.load(open(f"runs/builder/e101/{T}/{b}.json"))
    w=r["by_class"].get("wires",{})
    tot["freed_wires"]+=w.get("freed",0); tot["rej_wires"]+=w.get("shift_free_drc_rejected",0)
    tot["freed_all"]+=r["finish"]["before_unconn"]-r["finish"]["after_unconn"]
    ev=json.load(open(f"runs/builder/e101/{T}/{b}.events.json"))
    for e in ev:
        if "dump" in e:
            if not e["dump"] or e["dump"][0].get("kept"): continue
            for x in e["dump"]:
                if x["this_net"]==x["via_net"]: objs[(x["track_obj"],x["via_obj"],x["where"])]+=1
        if e.get("kept") is False and "worse" in e:
            tot["rejects"]+=1
            for k in e["worse"]: tot["worse_"+k]+=e["worse"][k]
        if e.get("kept") and e.get("worse"): tot["kept_worse"]+=1
print(dict(tot)); print({str(k):v for k,v in objs.items()})
