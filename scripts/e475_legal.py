"""E475 s2: try dropping one wire at a time, report check numbers. usage: python3 scripts/e475_legal.py 1 2 5"""
import subprocess, sys, json
for d in sys.argv[1:]:
    subprocess.run(["python3", "scripts/e475_plan.py", "--drop", d], capture_output=True)
    r = subprocess.run(["python3", "scripts/e475_check.py"], capture_output=True, text=True)
    line = [l for l in r.stdout.splitlines() if l.startswith('{"plan')]
    if not line:
        print(d, "FAIL", r.stderr[-200:])
        continue
    o = json.loads(line[0])
    print("drop", d, {k: o[k] for k in ("sbs", "sbs_sum", "loose_ends", "pad_hits", "clash_pairs", "vias")})
