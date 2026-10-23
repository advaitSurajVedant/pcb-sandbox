"""pcb-u9ks: register fr-keepout v44 = v40 command + --dangling-keep-connected (nothing from v41)."""
import json
import subprocess
from pathlib import Path

p = Path("router/candidates/fr-keepout.json")
d = json.loads(p.read_text())
v40 = json.loads(subprocess.check_output(["git", "show", "da9944fc:router/candidates/fr-keepout.json"]))
assert v40["version"] == 40
d["command"] = v40["command"] + ["--dangling-keep-connected"]
d["version"] = 44
d["note"] = ("v44 (pcb-u9ks): v40 command plus --dangling-keep-connected (the dangling clean-up undoes a deletion that "
             "adds an open). Not v41: no --via-price-second. Builder fast loop (600 s, informational): Horticulture "
             "OFF 1/2 clean, ON 2/2 clean; wavegen clean both arms; runtimes within 2x stored max. "
             "runs/builder/fr-keepout-v44/table.md. Earlier: ") + v40["note"]
p.write_text(json.dumps(d))
with open("registry/pending.txt", "a") as f:
    f.write("fr-keepout@v44\n")
print(d["command"][-3:], d["version"])

card = {
    "run_id": "2026-10-22-builder-u9ks-v44-guard",
    "role": "builder",
    "task": "pcb-u9ks",
    "hypothesis": "The dangling-wire guard (--dangling-keep-connected) on fresh full 600 s runs keeps Horticulture clean "
                  "where the unguarded clean-up can delete the wire to U501.10",
    "commit": "working tree (scripts/v44_fast.py, v44_launch.sh, v44_table.py, register_v44.py)",
    "config": {"budget_s": 600, "switch": "--dangling-keep-connected on top of v40 command",
               "arms": "OFF, ON; h1 h2 Horticulture, w1 wavegen"},
    "dataset": "dev-v2 boards Horticulture_Light_EQ (x2), wavegen",
    "seeds": [0],
    "budget": {"wall_s": 600, "gpu_h": 0},
    "used": {"wall_s": 1000, "gpu_h": 0},
    "outputs": ["runs/builder/fr-keepout-v44/table.md"],
    "informational_metrics": {"horticulture_OFF_clean": "1/2 (h1 457 s, 1 open)", "horticulture_ON_clean": "2/2",
                              "wavegen_clean": "OFF and ON clean", "rule": "R2"},
    "status": "done",
}
Path("registry/runs/2026-10-22-builder-u9ks-v44-guard.json").write_text(json.dumps(card, indent=1))
