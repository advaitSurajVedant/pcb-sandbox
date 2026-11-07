import json
from pathlib import Path
R=Path("runs/builder/e409"); out=["# E409 s1: own search lays every lifted net (informational)","","| run | lifted | laid | KiCad opens after (base 2) | new DRC | score pre->after | s |","|---|---|---|---|---|---|---|"]
det=[]
for t in ["w0","w0_rev","w1","w1_rev","w2","w2_rev"]:
    j=json.load(open(R/(t+".json")))
    out.append("| %s | %d | %d | %d | %s | %.3f -> %.3f | %s |"%(t,j["todo"],j["laid"],j["kicad_unrouted_after"],j["new_drc"] or 0,j["score_base"],j["score_after"],j["secs"]))
    if not t.endswith("rev") or True:
        det.append("%s not laid: "%t+"; ".join("%s(%s,%.0fmm,%s)"%(r["net"],r["class"],r["mm"],"found, new drc %s"%r["new_drc"] if r["found"] else "no path in box") for r in j["rows"] if not r.get("kept")))
out+=["","Gate (whole on >=2 of 3 squares): FAILED, 0 of 3 whole in either order. Laid copper never added DRC (every kept net checked).","Order: MISO/MOSI/BOOT0 first then longest first (fwd); reverse of that (rev).",""]+det
open(R/"s1.md","w").write("\n".join(out)+"\n")
print("\n".join(out)[:2500])
