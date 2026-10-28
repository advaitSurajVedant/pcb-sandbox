import os, time, json
D = "runs/wt/e14-v54-r1/runs/eval/fr-keepout@v54-e14-c1/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0"
out = {}
print(open(D + "/candidate.log").read()[-400:])
for a in ("v40", "plan"):
    w = f"{D}/e182_arms/{a}"
    print("==", a)
    print("err:", open(w + "/err.log").read()[-300:].replace("\n", " | "))
    print("log:", open(w + "/log.json").read()[:500])
    for f in ("routed.kicad_pcb", "log.json", "err.log"):
        p = f"{w}/{f}"
        print(f, os.path.getsize(p), time.strftime("%H:%M:%S", time.gmtime(os.path.getmtime(p))))
for f in ("candidate.log", "input.kicad_pcb"):
    print(f, time.strftime("%H:%M:%S", time.gmtime(os.path.getmtime(f"{D}/{f}"))))
