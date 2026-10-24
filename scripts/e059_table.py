import json,glob
tm=tt=0
for f in ["a","b"]:
    for l in open(f"runs/builder/bundle-core/e059/{f}/e2e_rows.txt"):
        if not l.startswith("{"): continue
        r=json.loads(l); s=r["summary"]; tm+=s["made"]; tt+=s["found"]
        v=r["v40_r123"]
        same=all(x[0]==r["drc"] and x[1]==r["unconnected"] for x in v)
        print(r["board"][8:30],"made/found",s["made"],s["found"],"open",r["unconnected"],"v40open",[x[1] for x in v],"drc_same",same)
print("share",tm,tt,round(tm/tt,2))
