"""pcb-vmu9: register fr-keepout v46 = v44 command + --dangling-trim-overhang + --post-retries 2 (not v45)."""
import json
from pathlib import Path

p = Path("router/candidates/fr-keepout.json")
d = json.loads(p.read_text())
assert d["version"] == 44
d["command"] = d["command"] + ["--dangling-trim-overhang", "--post-retries", "2"]
d["version"] = 46
d["note"] = ("v46 (pcb-vmu9): v44 command plus --dangling-trim-overhang (shortens a still-dangling wire to its nearest "
             "interior contact) and --post-retries 2 (a retry of the fallback, now with the trim in each try). "
             "Builder fast loop (600 s, informational): Horticulture 3/3 clean, wavegen and 74Logic clean; no post-retry "
             "try was needed (all first tries clean); runtimes within 2x stored max. "
             "runs/builder/fr-keepout-v46/table.md. Earlier: ") + d["note"]
p.write_text(json.dumps(d))
with open("registry/pending.txt", "a") as f:
    f.write("fr-keepout@v46\n")

card = {
    "run_id": "2026-10-23-builder-vmu9-v46",
    "role": "builder",
    "task": "pcb-vmu9",
    "hypothesis": "Trim plus post-retries 2 on top of the v44 guard keeps Horticulture clean in 3 of 3 fresh 600 s runs "
                  "without harming wavegen or 74Logic",
    "commit": "working tree (router/fr_keepout/__main__.py, scripts/v46_*.py, tests/test_post_retry_trim.py)",
    "config": {"budget_s": 600, "switch": "--dangling-trim-overhang --post-retries 2 on top of the v44 command"},
    "dataset": "dev-v2 boards Horticulture_Light_EQ (x3), wavegen, 74Logic_SA_ADC",
    "seeds": [0],
    "budget": {"wall_s": 1200, "gpu_h": 0},
    "used": {"wall_s": 1200, "gpu_h": 0},
    "outputs": ["runs/builder/fr-keepout-v46/table.md", "runs/builder/fr-keepout-v46/read.md"],
    "informational_metrics": {"horticulture_clean": "3/3", "wavegen_clean": True, "74logic_clean": True,
                              "rule": "R2"},
    "status": "done",
}
Path("registry/runs/2026-10-23-builder-vmu9-v46.json").write_text(json.dumps(card, indent=1))
print(d["command"][-3:], d["version"])
