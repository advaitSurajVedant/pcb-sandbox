import json, sys, time
from pathlib import Path
ROOT = Path("/home/advait/pcb-sandbox"); sys.path.insert(0, str(ROOT))
from eval import drc, metrics
C = ROOT / "runs/builder/e485/C"
b = Path(sys.argv[1]); t = time.time()
rep = drc.run(b, rules_from=C / "input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
r = rep["report"]
def has_kk(v):
    return any("KK" in (it.get("description") or "") for it in v.get("items") or [])
un = r.get("unconnected_items") or []
kk = [u for u in un if has_kk(u)]
print(json.dumps(dict(board=b.name, unconnected=rep.get("unconnected"), n_unconn_items=len(un), kk_unconn=len(kk), secs=round(time.time()-t))))
for u in kk[:10]:
    print([ (i.get("description") or "")[:90] for i in u["items"]])
dang = [v for v in r.get("violations") or [] if v.get("type") in ("track_dangling","via_dangling") and has_kk(v)]
print("kk dangling flags", len(dang))
