"""E584 step3: autopsy of each routed arm; prints one line per arm, JSON in runs/e584/autopsy_<arm>.json."""
import json, subprocess
for a in ("bobc-turned", "exg-u1-ours", "exg-u1-near"):
    d = "runs/e584/out/" + a
    out = "runs/e584/autopsy_%s.json" % a
    r = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "board", d + "/routed.kicad_pcb", "--input",
                        d + "/placed.kicad_pcb", "--json", out], capture_output=True, text=True)
    try:
        j = json.load(open(out))
        c = j.get("causes") or j.get("cause_counts") or {k: v for k, v in j.items() if not isinstance(v, (list, dict))}
        print(a, r.returncode, json.dumps(c)[:250])
    except Exception as e:
        print(a, r.returncode, repr(e)[:100], r.stderr[-150:])
