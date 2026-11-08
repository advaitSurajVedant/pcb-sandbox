import json,sys
p=sys.argv[1]; s=json.load(open(p))
for st in s:
    if st["id"]=="pour":
        st["does"]=st["does"]+" E429: a pour is also refused when an open end of another net that had a grid path (free/via) is walled in after it."
        st.setdefault("params",{})["PCB_POUR_GUARD"]="1"
        st["params"]["guard_rule"]="refuse if any other open end goes free/via -> wires/walled"
json.dump(s,open(p,"w"))
print([x["id"] for x in s if x["id"]=="pour"])
