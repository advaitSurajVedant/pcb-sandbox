"""E396: v64 entry sets its switches; snap_dsn on the handed DSNs (unsnapped, plan in) gives the E394 numbers; v63's
no-session fallback is still in __main__. usage: e396_check.py karabas_with.dsn aleste_with.dsn"""
import sys, os, json, collections, subprocess
sys.path.insert(0, ".")
import router.fr_keepout.v64 as v64
for k, v in v64.DEFAULTS.items():
    os.environ.setdefault(k, v)
from router.fr_keepout.snap_ends import snap_dsn
res = {"env": {k: os.environ[k] for k in v64.DEFAULTS}}
for name, p in zip(("karabas", "aleste"), sys.argv[1:3]):
    o, s = snap_dsn(open(p).read())
    res[name] = {k: (v if isinstance(v, (int, float, str)) else len(v)) for k, v in s.items()}
src = open("router/fr_keepout/__main__.py").read()
res["fallback_wired"] = "no session" in src.lower() or "nosession" in src.lower()
print(json.dumps(res)[:1500])
