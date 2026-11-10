import json
r=json.load(open("runs/builder/e489/s1.json"))
for n in ("aleste","karabas"):
    for k in ("freed","lost"):
        from collections import Counter
        L=r[n][k]
        print(n,k,len(L),dict(Counter(x["cls"] for x in L)),"d_line<=2:",sum(x["d_line"]<=2 for x in L),"busblk:",sum(bool(x["bus_blk"]) for x in L))
        for x in L[:8]: print("  ",x["net"][:24],x["cls"],x["length"],x["at"],x["d_line"],x["d_at"],x["n_plain"],x["n_C"])
t=r["table2"]
for b,v in t.items(): print(b[8:34],v.get("opens"),v.get("inside"),v.get("outside"),v.get("bundles"),v.get("err"))
for n in ("aleste","karabas"): print(n,r[n]["classes"])
