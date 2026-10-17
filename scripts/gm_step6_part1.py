"""pcb-zqq3 PART 1: opens inside predicted / rule / union bundles for near boards (1-16 opens) of stored runs."""
import json
import subprocess
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import drc, metrics  # noqa: E402
from router.fr_keepout import bundles, fallback  # noqa: E402
OUT = ROOT / "runs/builder/grouping-model/step6"
OUT.mkdir(parents=True, exist_ok=True)
jobs = []
for i in (1, 2, 3):
    rd = ROOT / ("runs/eval/fr-keepout@v34-e9-r%d/dev-v2-rs" % i)
    jobs.append(("dev-v2", i, rd, "s0"))
for i in (1, 2):
    rd = ROOT / ("runs/eval/joint-search-v5-place-v2-rs-e9-pin34-r%d/place-v2-rs" % i)
    jobs.append(("place-v2", i, rd, ""))
rows = []
for suite, ri, rd, sub in jobs:
    path = rd / ("results.jsonl" if suite == "dev-v2" else "rows.jsonl")
    for ln in open(path):
        r = json.loads(ln)
        t = r["tiers"]
        n = t["detail"].get("unconnected_legal")
        if t.get("clean_pass") or not n or n > 16:
            continue
        bid = r["board"]
        bd = rd / bid / sub if sub else rd / bid
        inp = bd / "input.kicad_pcb" if suite == "dev-v2" else bd / "place/placed.kicad_pcb"
        if not inp.exists():
            inp = bd / "placed.kicad_pcb"
        row = {"suite": suite, "board": bid.removeprefix("pcbench__"), "run": ri, "opens": n}
        try:
            p = subprocess.run(["/usr/bin/python3", str(ROOT / "scripts/gm_step6_bundles.py"), str(inp)],
                               capture_output=True, text=True, timeout=120, cwd=str(ROOT))
            d = json.loads([x for x in p.stdout.splitlines() if x.startswith("{")][-1])
            res = drc.run(bd / "routed.kicad_pcb", rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
            pos = fallback.connections_pos(res["report"])
            row["drc_open"] = len(pos)
            a = d["bundles"]
            b = d["rule"]
            for k, bl in (("pred", a), ("rule", b), ("union", a + b)):
                dd = dict(d, bundles=bl)
                row[k] = sum(1 for w in bundles.bundle_of(pos, dd) if w)
            row["npred"] = len(a)
            row["nrule"] = len(b)
        except Exception as e:  # noqa: BLE001
            row["err"] = type(e).__name__ + ": " + str(e)[:80]
        ci = r.get("candidate_info") or {}
        row["total_s"] = ci.get("total_s") or (r.get("router") or {}).get("wall_s") or r.get("runtime_s")
        rows.append(row)
(OUT / "part1.json").write_text(json.dumps(rows, indent=0))
cols = ["suite", "board", "run", "opens", "drc_open", "pred", "rule", "union", "npred", "nrule", "total_s", "err"]
md = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
for w in rows:
    md.append("| " + " | ".join(str(w.get(c, "")) for c in cols) + " |")
(OUT / "part1.md").write_text("\n".join(md) + "\n")
print(json.dumps({"rows": len(rows), "errs": sum(1 for w in rows if "err" in w)}))
