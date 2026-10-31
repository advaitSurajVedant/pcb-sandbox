import json,glob
L=["# E257 step 1 part B (arm S) - informational","","GO line: kept >= 1719 (v40 1319), 0 opens, 0 new DRC. RESULT: NO-GO.","",
"| board | tried | joined | accepted | rej: no own copper <=3mm | rej: join blocked | rej: not simple chain | rej: same pt | rej: kept-not-up | kept v40 | kept new | opens | DRC v40 / new |","|"+"---|"*13]
T0=T1=0
for f in sorted(glob.glob("runs/builder/e257/s1_*.json")):
    r=json.load(open(f));s=r["stats"];j=r["rejected"]
    d=lambda x: x.get("violations", x.get("total", str(x)[:40])) if isinstance(x,dict) else x
    T0+=r["kept0"];T1+=r["kept1"]
    L.append(f"| {r['board'][9:35]} | {s.get('tried',0)} | {s.get('joined',0)} | {s.get('accepted',0)} | {j.get('join:no own copper within 3mm',0)} | {j.get('join:join blocked',0)} | {j.get('join:not a simple 2-pin chain',0)} | {j.get('join:same point',0)} | {j.get('kept-not-up',0)} | {r['kept0']} | {r['kept1']} | {r['opens0']}->{r['opens1']} | {d(r['drc0'])} / {d(r['drc1'])} |")
L+=["",f"TOTAL kept {T0} -> {T1}. Clearance incl. board edge (0.3) and both layers' pads/vias at joins checked. Joins: straight or dogleg <=3 mm on the run's layer only.",
"Lesson: the free lane exists (part A) but its free runs sit away from the follower's own copper; a <=3 mm join finds no copper in ~95% of tries. Needs a long searched join / via, i.e. the part that failed in E213/E256."]
open("runs/builder/e257/s1.md","w").write("\n".join(L));print("\n".join(L[4:]))
