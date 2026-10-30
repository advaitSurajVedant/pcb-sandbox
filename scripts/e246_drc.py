import collections
import json

for f in ("plain_input", "sequence_off"):
    d = json.load(open("runs/builder/e246/DE1/%s_drc.json" % f))
    print(f, dict(collections.Counter(v["type"] for v in d["violations"])))
