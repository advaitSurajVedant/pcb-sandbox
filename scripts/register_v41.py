"""pcb-48oi: register fr-keepout v41 = tidy-small-v1 (v40 command + --via-price-second 1000)."""
import json
from pathlib import Path

p = Path("router/candidates/fr-keepout.json")
d = json.loads(p.read_text())
assert d["version"] == 40 and "--via-price-second" not in d["command"]
d["command"] = d["command"] + ["--via-price-second", "1000"]
d["version"] = 41
d["note"] = ("v41 = tidy-small-v1 (pcb-48oi): v40 command plus --via-price-second 1000: on boards with at most 120 pads "
             "that end clean, a second full pass with Freerouting via cost 1000 replaces the route only if it is also "
             "clean and has fewer vias; larger boards run v37's path unchanged (tests/test_via2_large_board.py). "
             "Builder numbers, informational, 26 small boards vs v37 median: vias one-sided closer 5 / further 1, bends "
             "6/3, side by side 9/0, bundles 5/5; no small board lost clean where the pass acted. "
             "runs/builder/tidy-small-r2/partA.md. Earlier: ") + d["note"]
p.write_text(json.dumps(d))
with open("registry/pending.txt", "a") as f:
    f.write("fr-keepout@v41\n")
print(d["command"][-3:], d["version"])
