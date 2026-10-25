import sys, time, json, glob
sys.path.insert(0, ".")
from scripts.e100_d003 import AUT, NAMES, ROOT
import router.bundle_finish.finish as F
from router.bundle_finish.blocked import Model
s = sys.argv[1]
a = json.load(open([x for x in glob.glob(AUT + "pcbench__*.json") if NAMES[s] in x][0]))
src = ROOT + "/" + a["routed"]
t = time.monotonic(); r = F.drc(src); print("drc", round(time.monotonic() - t, 1), flush=True)
op = F.opens(r); print("opens", len(op), flush=True)
t = time.monotonic(); m = Model(src, F.SCALE, F.CMIN, None); print("model", round(time.monotonic() - t, 1), m.nx, m.ny, flush=True)
net, ia, ib = op[0]
A, B = F._ends(m.b, ia, ib)
t = time.monotonic(); x = m.solve(net, A[:2], B[:2], 1500000, A[2], B[2]); print("solve", round(time.monotonic() - t, 1), x["reach"], flush=True)
