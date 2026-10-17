"""pcb-ksyd PART 1: table of the large dev-v2 boards in the 3 stored v34 e9 runs (no routing; one DRC per unclean
routed board to count open connections inside predicted bundles). Writes runs/builder/grouping-model/step3/part1.json
and table.md part 1. Prints one JSON line."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import drc, metrics  # noqa: E402
from router.fr_keepout import bundles, fallback  # noqa: E402

OUT = ROOT / "runs/builder/grouping-model/step3"
OUT.mkdir(parents=True, exist_ok=True)
suite = json.load(open(ROOT / "eval/suites/dev-v2.json"))["boards"]
large = {b["id"]: b["stats"]["pads"] for b in suite if b["stats"]["pads"] > 250}
runs = [ROOT / f"runs/eval/fr-keepout@v34-e9-r{i}/dev-v2-rs" for i in (1, 2, 3)]
rows = []
bcache = {}
for bid in sorted(large):
    for ri, rd in enumerate(runs, 1):
        line = [json.loads(ln) for ln in open(rd / "results.jsonl") if json.loads(ln)["board"] == bid]
        if not line:
            continue
        r = line[0]
        t = r["tiers"]
        ci = r["candidate_info"]
        fb = ci.get("fallback") or {}
        row = {"board": bid.removeprefix("pcbench__"), "pads": large[bid], "run": ri, "clean": t.get("clean_pass"),
               "opens": t["detail"].get("unconnected_legal"), "t2": t.get("T2_legal_completion"),
               "fr_unrouted": (ci.get("fr_final") or {}).get("unrouted"),
               "reroute_after": (ci.get("reroute") or {}).get("after"),
               "fb_before": fb.get("before"), "fb_after": fb.get("after"), "fb_tried": fb.get("tried"),
               "fb_stopped": fb.get("stopped"), "fb_added": fb.get("added"), "total_s": ci.get("total_s"),
               "runtime_s": r["runtime_s"], "in_bundle": None}
        if not row["clean"] and row["opens"]:
            sd = rd / bid / "s0"
            try:
                if bid not in bcache:
                    bcache[bid] = bundles.compute_sub(sd / "input.kicad_pcb", 120)
                res = drc.run(sd / "routed.kicad_pcb", rules_from=sd / "input.kicad_pcb",
                              severity_overrides=metrics.POLICY, return_report=True)
                pos = fallback.connections_pos(res["report"])
                row["drc_open"] = len(pos)
                row["in_bundle"] = bundles.order_open(pos, bcache[bid])[1] if bcache[bid] else None
            except Exception as e:  # noqa: BLE001
                row["err"] = f"{type(e).__name__}: {str(e)[:80]}"
        rows.append(row)
(OUT / "part1.json").write_text(json.dumps(rows, indent=0))
md = ["| board | pads | run | clean | opens | in bundle | fr unrouted | reroute after | fallback before>after | fb stopped | total s |",
      "|---|---|---|---|---|---|---|---|---|---|---|"]
for w in rows:
    md.append(f"| {w['board']} | {w['pads']} | {w['run']} | {w['clean']} | {w['opens']} | {w['in_bundle']} | "
              f"{w['fr_unrouted']} | {w['reroute_after']} | {w['fb_before']}>{w['fb_after']} | {w['fb_stopped']} | {w['total_s']} |")
(OUT / "part1.md").write_text("\n".join(md) + "\n")
print(json.dumps({"rows": len(rows), "unclean": sum(1 for w in rows if not w["clean"])}))
