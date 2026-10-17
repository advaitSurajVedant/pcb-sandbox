"""Run under /usr/bin/python3 (pcbnew): predicted (model v2) and rule (groups.py) bundles of one board. argv: board."""
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.fr_keepout import bundles, groups  # noqa: E402
d = bundles.compute(sys.argv[1])
rg = groups.find_groups(d["conns"], 0.4, reach_pitches=4.0)
d["rule"] = [{"conns": g["conns"], "nets": g["nets"]} for g in rg]
print(json.dumps(d))
