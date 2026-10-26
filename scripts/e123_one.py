import sys, json, time
sys.path.insert(0, "scripts"); sys.path.insert(0, ".")
import e123_miss as M
b = sys.argv[1]
t = time.time()
r = M.work((b, 200.0))
print(json.dumps(r)[:1800], time.time() - t)
