"""E394 step 3: snap_dsn with and without fan-out stubs. usage: e394_fan_run.py in.dsn out_prefix"""
import sys, os, json
sys.path.insert(0, ".")
from router.fr_keepout.snap_ends import snap_dsn
t = open(sys.argv[1]).read()
for fan in ("0", "1"):
    os.environ["PCB_E394_FANOUT"] = fan
    o, s = snap_dsn(t)
    open("%s%s.dsn" % (sys.argv[2], fan), "w").write(o)
    s = dict(s)
    s["stubs"] = len(s.get("stubs", []))
    print(fan, json.dumps(s))
