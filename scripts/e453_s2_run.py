"""E453 s2: run the bend table with the lead-from-start fix off and on. usage: python3 scripts/e453_s2_run.py -> prints one line per tag."""
import os, subprocess, json
import sys
for tag, v in [x for x in (("s2off", "0"), ("s2", "1")) if x[0] in sys.argv[1:]]:
    env = dict(os.environ, PCB_E453="1", PCB_E453_LEAD0=v)
    r = subprocess.run(["python3", "scripts/e453_s1.py", "karabas-nano", tag], env=env, capture_output=True, text=True)
    try:
        s = json.load(open(f"runs/builder/e453/{tag}.json"))["summary"]
        print(tag, {k: s[k] for k in ("tried", "nobend", "ok", "decisions", "decisions_all_ok", "rect_pad_hits", "shape_pad_hits", "e453_why")})
    except Exception as e:
        print(tag, "err", e, r.stderr[-300:])
