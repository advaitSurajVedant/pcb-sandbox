"""E394: snap_dsn on a DSN file. usage: e394_snap_run.py in.dsn out.dsn [tol_um]"""
import sys, json
sys.path.insert(0, ".")
from router.fr_keepout.snap_ends import snap_dsn
o, s = snap_dsn(open(sys.argv[1]).read(), float(sys.argv[3]) if len(sys.argv) > 3 else 10.0)
open(sys.argv[2], "w").write(o)
print(json.dumps(s))
