import json, statistics as S
D=json.load(open("runs/builder/e400/links.json"))
rows=[r for v in D.values() for r in v]
def med(x):
    x=[a for a in x if a is not None]; return round(S.median(x),3) if x else None
for c in ("edge_pin","via","pad"):
    R=[r for r in rows if r["cls"]==c]
    print(c,len(R),"dsn_wire_end med",med([r.get("d_dsn_wire_end") for r in R]),"designer_wire_end med",med([r.get("d_designer_wire_end") for r in R]),
      "gt0.01:",sum(1 for r in R if (r.get("d_dsn_wire_end") or 0)>0.01),"gt0.3:",sum(1 for r in R if (r.get("d_dsn_wire_end") or 0)>0.3))
R=[r for r in rows if r["cls"]=="edge_pin"]
print("edge pins with 0 wire ends at pin:",sum(1 for r in R if r["n_dsn_wire_ends_at_pin"]==0),"with >=2:",sum(1 for r in R if r["n_dsn_wire_ends_at_pin"]>=2))
R=[r for r in rows if r["cls"]=="pad"]
print("pad: dsn wire end farther than pad radius:",sum(1 for r in R if (r["d_dsn_wire_end"] or 0)>r["pad_radius"]),"of",len(R))
R=[r for r in rows if r["cls"]=="via"]
print("via: n vias on net med",med([r["n_vias_on_net"] for r in R]),"via>0.01 from dsn wire end",sum(1 for r in R if (r["d_dsn_wire_end"] or 0)>0.01),"designer via >0.01",sum(1 for r in R if (r.get("d_designer_via") or 0)>0.01))
