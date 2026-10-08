"""Show how clamp_dsn changes a DSN: python scripts/try_clamp.py <board.dsn> <min_w> <min_c> <min_via> (mm)."""
import difflib
import sys

from router.fr_keepout import keepout as k

t = open(sys.argv[1]).read()
o = k.clamp_dsn(t, {"min_track_width": float(sys.argv[2]), "min_clearance": float(sys.argv[3]),
                    "min_via_diameter": float(sys.argv[4])})
d = [x for x in difflib.unified_diff(t.splitlines(), o.splitlines(), lineterm="", n=0)
     if x[0] in "+-" and x[:3] not in ("+++", "---")]
print(len(d))
print("\n".join(d[:16]))
