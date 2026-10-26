import json
from pathlib import Path
import numpy as np
n = "kitspace_120-channel-test-board"
p = json.load(open("runs/builder/e149/p_" + n + ".json"))
v = np.array(list(p.values()))
print(np.quantile(v, [0, .1, .25, .5, .75, .9, 1]).round(3))
rows = [json.loads(line) for line in open("runs/builder/e145/table.jsonl")]
print("eval rows crossings None:", sum(r["crossings"] is None for r in rows if r["split"] == "eval"), "train:",
      sum(r["crossings"] is None for r in rows if r["split"] == "train"))
