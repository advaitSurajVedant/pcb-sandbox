"""usage: e203_one.py <tag> <board> [force]  -> one eval.run_suite on dev-v2-rs2 with the real v58 command; prints one JSON line."""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
tag, b = sys.argv[1], sys.argv[2]
cmd = [sys.executable, "-m", "router.fr_keepout.e182_both", "{input}", "{output}", "{budget_s}", "{seed}",
       "--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
       "--dangling-clean", "--power-pour-after", "--retry-left"]
out = ROOT / "runs/builder/e203"
sp = out / (tag + ".spec.json")
sp.write_text(json.dumps({"id": tag, "command": cmd, "seeds": [0]}))
env = dict(os.environ)
if len(sys.argv) > 3:
    env["PCB_E203_FORCE_BOTH"] = "1"
subprocess.run([sys.executable, "-m", "eval.run_suite", str(sp), "dev-v2-rs2", "--boards", b, "--skip-gate"],
               cwd=ROOT, env=env, stdout=open(out / (tag + ".o"), "w"), stderr=open(out / (tag + ".e"), "w"))
d = ROOT / "runs/eval" / tag / "dev-v2-rs2" / b / "s0"
r = json.loads((ROOT / "runs/eval" / tag / "dev-v2-rs2/results.jsonl").read_text().splitlines()[0])
t = r.get("tiers", {})
pk = json.loads((d / "e182.json").read_text()) if (d / "e182.json").exists() else {}
print(json.dumps({"b": b[:30], "T1": t.get("T1_shorts"), "T2": t.get("T2_legal_completion"), "T3": t.get("T3_drc_errors"),
                  "pick": pk.get("pick"), "keys": pk.get("keys"), "rt": pk.get("runtime_s")}))
