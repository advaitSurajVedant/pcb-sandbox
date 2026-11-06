import sys
sys.path.insert(0,'.')
from router.fr_keepout.snap_ends import snap_dsn, split_tjunctions
t=open(sys.argv[1]).read()
for tol in (25,100,300):
    print(tol, split_tjunctions(t,tol)[1])
print(snap_dsn(t)[1])
