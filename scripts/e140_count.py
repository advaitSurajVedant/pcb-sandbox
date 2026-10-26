import json
import subprocess

out = {}
for short in ("A-PSLab", "A-karabas"):
    for arm in ("T", "U"):
        p = "runs/builder/e138/run/%s/e136-work/plan.kicad_pcb" % short
        r = subprocess.run(["/usr/bin/python3", "-m", "router.fr_keepout.e140_take", p, arm, "--dry"], capture_output=True, text=True)
        try:
            out[short + "-" + arm] = json.loads([ln for ln in r.stdout.splitlines() if ln.startswith("{")][-1])
        except Exception:
            out[short + "-" + arm] = {"err": r.stderr[-300:]}
json.dump(out, open("runs/builder/e140/s1.json", "w"), indent=1)
keys = ("left", "planned_nets", "T_nets", "U_nets", "planned_connections_removed", "err")
for k, v in out.items():
    print(k, {x: v.get(x) for x in keys if x in v})
