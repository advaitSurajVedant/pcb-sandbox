import sys
sys.path.insert(0, '.')
from router.fr_keepout.snap_ends import snap_dsn
t = open(sys.argv[1]).read()
o, s = snap_dsn(t, float(sys.argv[3]))
open(sys.argv[2], 'w').write(o)
print(s)
