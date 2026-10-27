import json, os, glob
root = "runs/e143/e176-e161"
for b in sorted(os.listdir(root)):
    if not b.startswith("pcbench__"): continue
    d = f"{root}/{b}"
    print("==", b[9:30])
    try: print(open(d + "/err.log").read()[:400])
    except Exception as e: print("noerr", e)
    L = json.load(open(d + "/log.json"))
    print(json.dumps(L.get("e161"))[:500], L.get("budget_s"))
    for f in ("routed.kicad_pcb", "e161-plan/routed.kicad_pcb"):
        p = f"{d}/{f}"
        print(f, os.path.exists(p) and os.path.getmtime(p))
