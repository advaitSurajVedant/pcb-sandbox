"""pcb-n5fn: register fr-keepout v40 (v39 command + --retry-left)."""
import json
from pathlib import Path

p = Path("router/candidates/fr-keepout.json")
d = json.loads(p.read_text())
assert d["version"] == 39 and "--retry-left" not in d["command"]
d["command"] = d["command"] + ["--retry-left"] if d["command"][-1] != "{output}" else d["command"]
if "--retry-left" not in d["command"]:
    d["command"].append("--retry-left")
d["version"] = 40
d["note"] = ("v40 (pcb-n5fn): v39 command plus --retry-left: when the whole route ends with opens or shorts and the time "
             "left (minus the pour's minimum + reserve) is at least 1.5 x the attempt's duration + 20 s, the whole route is "
             "run again into a temp folder with the time left as its budget; a retry is kept only if its score (shorts, "
             "opens, errors) is strictly better. Clean attempt 1: no retry, output unchanged. Informational fast loop "
             "(budget 530): wavegen 3/3 clean (no retry needed), rtc 4/4 clean (r4: attempt 1 open, retry 2 clean, 85 s), "
             "mppt-2420-hc clean with +3V3 pour kept (301 s; retry skipped: time), Horticulture clean 298 s. "
             "runs/builder/fr-keepout-v40/table.md. Earlier: ") + d["note"]
p.write_text(json.dumps(d))
with open("registry/pending.txt", "a") as f:
    f.write("fr-keepout@v40\n")
print(d["command"][-4:], d["version"])
