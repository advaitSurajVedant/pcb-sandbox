"""pcb-512 step 5 (4): verify data/boards/placement: P0 on final paths, free parts outside the outline, T0 on 3.

Prints one JSON summary line.
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "scripts"))
sys.path.insert(0, str(R))
import place_p0  # noqa: E402

dirs = sorted((R / "data/boards/placement").iterdir())
with ThreadPoolExecutor(6) as ex:
    res = list(ex.map(place_p0.one, dirs))
bad = [r["board"] for r in res if not r["pass"]]
print(json.dumps({"n": len(res), "pass": len(res) - len(bad), "bad": bad}))
