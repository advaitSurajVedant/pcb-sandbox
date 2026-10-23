import json
rows=[json.loads(l) for l in open("runs/builder/bundle-core/step11/e2e_rows.txt") if l.startswith("{")]
out=["board | found | made | handed off | core s | total s | drc | unconnected | v40 drc/unconn (3 runs) | lost"]
f=m=0
for r in rows:
    s=r["summary"]; v=r["v40_r123"]
    lost = r["unconnected"]>0 and all(x[1]==0 for x in v)
    out.append(" | ".join(map(str,[r["board"][8:],s["found"],s["made"],s["handed_off"],r["core_s"],r["total_s"],r["drc"],r["unconnected"],v[0],"LOST" if lost else ""])))
    if "Thremal" not in r["board"]: f+=s["found"]; m+=s["made"]
out.append(f"share on the 10: made {m} of {f}; v1 160 of 242")
open("runs/builder/bundle-core/step11/table.md","w").write("\n".join(out)+"\n")
print("\n".join(o[:200] for o in out))
