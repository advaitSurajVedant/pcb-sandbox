"""pcb-bcw0 step 3 PART A: per open on the stored 600 s routes of mppt/pwm: blocking bundles; errors beyond designer.
    python3 scripts/bcw0_step3a.py   -> runs/builder/pcb-bcw0/step3a.json"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
from eval import drc, metrics, sexpr  # noqa: E402
from router.fr_keepout import bundle_ripup, bundles, fallback  # noqa: E402

SRC = ROOT / "runs/builder/pcb-n67j/out600_work"
EV = ROOT / "runs/eval/fr-keepout@v34-e9-r1/dev-v2-rs"
res = {}
for b in ["pcbench__mppt-2420-hc_mppt-2420-hc", "pcbench__pwm-2420-lus_pwm-2420-lus"]:
    routed = SRC / b / "routed.kicad_pcb"
    inp = EV / b / "s0/input.kicad_pcb"
    row = {}
    try:
        t = metrics.tiers(inp, routed)
        row["tiers"] = {k: v for k, v in t.items() if not isinstance(v, (dict, list))}
        row["detail_keys"] = list((t.get("detail") or {}))[:25]
        row["detail_scalars"] = {k: v for k, v in (t.get("detail") or {}).items() if isinstance(v, (int, float, str, bool))}
    except Exception as e:  # noqa: BLE001
        row["tiers_error"] = f"{type(e).__name__}: {str(e)[:200]}"
    bd = bundles.compute_sub(inp)
    row["bundles"] = len((bd or {}).get("bundles", []))
    if bd:
        bnet = {n: k for k, bb in enumerate(bd["bundles"]) for n in bb["nets"]}
        r = drc.run(routed, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)["report"]
        tree = sexpr.parse_file(routed)
        row["blockers"] = []
        for net, ua, ub, pa, pb in fallback.connections_pos(r):
            blk = bundle_ripup.blockers(tree, net, pa, pb, bnet, 0.2, 0.15)
            row["blockers"].append({"net": net, "pa": pa, "pb": pb,
                                    "bundles": {str(k): {"items": len(v), "nets": len(bd["bundles"][k]["nets"])}
                                                for k, v in blk.items()}})
    res[b] = row
Path(ROOT / "runs/builder/pcb-bcw0/step3a.json").write_text(json.dumps(res, indent=1, default=str))
for b, r in res.items():
    print(b[9:20], r.get("tiers"), r.get("tiers_error"), "bundles", r["bundles"])
    print(" scalars", json.dumps(r.get("detail_scalars"), default=str)[:500])
    for x in r.get("blockers", []):
        print(" ", x["net"], x["bundles"])
