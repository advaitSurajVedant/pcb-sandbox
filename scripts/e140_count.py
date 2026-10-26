import json, subprocess, sys
from pathlib import Path
R = Path("runs/builder/e138/run")
CODE = ("import sys,json,os;from router.fr_keepout.e140_take import take;"
        "r=take(sys.argv[1],sys.argv[2],sys.argv[3],dry=True);r.pop('nets',None);"
        "sys.stdout.write('\\n'+json.dumps(r)+'\\n');sys.stdout.flush();os._exit(0)")
out = {}
for short in sys.argv[1:]:
    for arm in ("N", "K", "K15"):
        d = R / ("A-" + short)
        r = subprocess.run(["/usr/bin/python3", "-c", CODE, str(d / "e136-work/plan.kicad_pcb"), arm,
                            str(d / "in/input.kicad_pcb")], capture_output=True, text=True)
        l = [x for x in r.stdout.splitlines() if x.startswith("{")]
        out[arm + "-" + short] = json.loads(l[-1]) if l else r.stderr[-200:]
Path("runs/builder/e140/s3_counts.json").write_text(json.dumps(out, indent=1))
for k, v in out.items():
    print(k, v if isinstance(v, str) else {x: v.get(x) for x in ("left", "planned_nets", "sel_nets", "planned_connections_removed", "K_planned_total")})
