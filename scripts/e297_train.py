"""E297: fit the pairwise ranker on all 8 E292 boards (label opens) -> router/search/e297_weights.json."""
import json, sys
sys.path.insert(0, 'scripts')
import numpy as np
import e297_s1 as s
by = s.load()
data = [(s.zs([r['f'] for r in rs]), np.array([r['opens'] for r in rs], float)) for rs in by.values()]
w = s.fit(data, 'opens')
json.dump({"features": s.FN, "w": [float(x) for x in w], "boards": len(by), "rows": sum(len(v) for v in by.values())},
          open('router/search/e297_weights.json', 'w'))
print(json.dumps({"w": [round(float(x), 2) for x in w], "boards": len(by)}))
