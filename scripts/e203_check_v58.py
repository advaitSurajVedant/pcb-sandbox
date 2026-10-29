"""E203 step 2 check: v56's run-both command (router.fr_keepout.e182_both) on today's fixed tree, through eval.run_suite,
on beast-phat, deskbot, flypi at once. Writes runs/builder/e203/check_v58.json; one JSON line per board."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
B = ["pcbench__beast-phat_beast-phat", "pcbench__deskbot_breakout", "pcbench__kitspace_flypi"]
out = ROOT / "runs/builder/e203"
out.mkdir(parents=True, exist_ok=True)
cmd = [sys.executable, "-m", "router.fr_keepout.e182_both", "{input}", "{output}", "{budget_s}", "{seed}", "--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal", "--dangling-clean", "--power-pour-after", "--retry-left"]
ps = []
for i, b in enumerate(B):
    sp = out / f"v58spec{i}.json"
    sp.write_text(json.dumps({"id": f"e203v58-chk{i}", "command": cmd, "seeds": [0]}))
    ps.append(subprocess.Popen([sys.executable, "-m", "eval.run_suite", str(sp), "dev-v2-rs2", "--boards", b, "--skip-gate"],
                               cwd=ROOT, stdout=open(out / f"v58o{i}.txt", "w"), stderr=open(out / f"v58e{i}.txt", "w")))
for p in ps:
    p.wait()
res = []
for i, b in enumerate(B):
    f = ROOT / f"runs/eval/e203v58-chk{i}/dev-v2-rs2/results.jsonl"
    for ln in (f.read_text().splitlines() if f.exists() else []):
        r = json.loads(ln)
        t = r.get("tiers", {})
        d = ROOT / f"runs/eval/e203v58-chk{i}/dev-v2-rs2/{b}/s0"
        pk = json.loads((d / "e182.json").read_text()) if (d / "e182.json").exists() else {}
        res.append({"board": b[:40], "status": r.get("status"), "out": (d / "routed.kicad_pcb").exists(),
                    "T0": t.get("T0_integrity"), "T1": t.get("T1_shorts"), "T2": t.get("T2_legal_completion"),
                    "T3": t.get("T3_drc_errors"), "pick": pk.get("pick"), "keys": pk.get("keys")})
(out / "check_v58.json").write_text(json.dumps(res, indent=1))
for r in res:
    print(json.dumps(r))
