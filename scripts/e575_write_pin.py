"""E575: write data/e575_pin_v74.json (explicit v74 inner-router pin) and check load_pin_spec accepts it."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import place_suite  # noqa: E402

head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
pin = {"name": "fr-keepout v74", "commit": head, "eval_commit": "88a24b80", "budget_s": 600.0, "seed": 0,
       "command": ["uv", "run", "python", "-m", "router.fr_keepout.v74", "{input}", "{output}", "{budget_s}", "{seed}",
                   "--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup",
                   "--grid-legal", "--dangling-clean", "--power-pour-after", "--retry-left"]}
out = ROOT / "data/e575_pin_v74.json"
out.write_text(json.dumps(pin, indent=1) + "\n")
print(place_suite.load_pin_spec(out)["commit"])
