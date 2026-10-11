"""pcb-bq5 item 0e: --ic-margin 4 on motor gives a sha256 different from state 0's (= placement-v4's stored one)."""
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
b = "motor-3xdrv8833-hw_ver1"
src = root / "data/boards/placement" / b
want = json.load(open(root / "tests/data/placement_v4_sha256.json"))[b]
res = {}
with tempfile.TemporaryDirectory() as td:
    for k, extra in (("state0", []), ("icm4", ["--ic-margin", "4"])):
        o = Path(td) / (k + ".kicad_pcb")
        subprocess.run([sys.executable, "-m", "router.place.placer", str(src / "input.kicad_pcb"), str(src / "fixed.json"),
                        str(o), "--budget-s", "300", "--channel", "1", "--spread", "2", *extra], cwd=root,
                       capture_output=True, text=True)
        res[k] = hashlib.sha256(o.read_bytes()).hexdigest()[:16]
print(json.dumps({"state0": res["state0"], "icm4": res["icm4"], "v4_stored": want[:16],
                  "state0_eq_v4": res["state0"] == want[:16], "icm4_differs": res["icm4"] != res["state0"]}))
