import json, collections
R="runs/builder/e204"
for b in ["kitspace_PSLab","kitspace_120-channel-test-board"]:
    for a,d in [("model",f"{R}/e228use/{b}-model"),("random",f"{R}/{b}-random"),("oracle",f"{R}/{b}-oracle")]:
        for f in ["drc.json","drc_input.json"]:
            try:
                j=json.load(open(f"{d}/{f}")); v=j.get("violations",[])
                print(b[9:],a,f,dict(collections.Counter(x["type"] for x in v)))
            except Exception as e: print(b[9:],a,f,e)
            if a!="model": break
