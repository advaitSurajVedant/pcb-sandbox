import json
import sys
import time

sys.path.insert(0, "scripts")
sys.path.insert(0, ".")
import e122_gate as X  # noqa: E402

b = X.pick_boards()[int(sys.argv[1])]
t = time.time()
r = X.work((b, float(sys.argv[2]) if len(sys.argv) > 2 else 150.0))
print(b, round(time.time() - t), json.dumps(r, default=str)[:1800])
