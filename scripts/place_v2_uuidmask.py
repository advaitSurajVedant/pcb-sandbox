"""pcb-jm6r informational: per board, is work/<id> input+reference equal to runs/builder/pl/<id> after masking uuids
(line by line), and sorted-line equal? Writes runs/builder/place-v2-build/uuidmask.json; prints a summary."""
import json
import re
from pathlib import Path

R = Path(__file__).resolve().parent.parent
B = R / "runs/builder/place-v2-build"
U = re.compile(r'"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"')
ids = json.load(open(R / "data/manifests/place-v2-candidates.json"))["ids_B"]
res = {}
for i in ids:
    r = {}
    for f in ("input.kicad_pcb", "reference.kicad_pcb"):
        a = [U.sub('"U"', x) for x in (B / "work" / i / f).read_text().splitlines()]
        p = [U.sub('"U"', x) for x in (R / "runs/builder/pl" / i / f).read_text().splitlines()]
        r[f] = "masked-equal" if a == p else ("sorted-equal" if sorted(a) == sorted(p) else "differs")
    res[i] = r
json.dump(res, open(B / "uuidmask.json", "w"), indent=1)
from collections import Counter
print(json.dumps(Counter(v["input.kicad_pcb"] + "/" + v["reference.kicad_pcb"] for v in res.values())))
