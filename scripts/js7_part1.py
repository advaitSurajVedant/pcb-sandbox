"""pcb-auu0 part 1: for the 3 early-finishing boards, open required connections, parts at their ends, variants tried.
Reads stored js-v5 r1/r2 runs; writes runs/builder/joint-search-v7/part1.md and the smoke result of make_variants."""
import json
import sys
from pathlib import Path

R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from eval import connectivity  # noqa: E402
from router.place import pcb_ops  # noqa: E402
from router.search import open_moves as om  # noqa: E402

BOARDS = ["LED_port-status", "LiPoSensor_lipo_sensor", "bypass_crossmix_bypass_crossmix"]
RUNS = ["runs/eval/joint-search-v5-place-v2-rs-e9-pin34-r%d/place-v2-rs" % i for i in (1, 2)]
rows, notes = [], []
for bid in BOARDS:
    for ri, run in enumerate(RUNS, 1):
        base = R / run
        cand = [d for d in base.iterdir() if d.is_dir() and (d.name == bid or d.name.startswith(bid))]
        if not cand:
            rows.append(f"| {bid} | r{ri} | board dir not found |")
            continue
        d = cand[0]
        req = connectivity.required_of(d / "place/placed.kicad_pcb")
        opens = om.open_groups(req, connectivity.clusters(d / "routed.kicad_pcb"))
        parts = pcb_ops.dump(d / "place/placed.kicad_pcb", d / "place/fixed.json")["parts"]
        byref = {p["ref"]: p for p in parts}
        cands = om.candidates(opens, parts)
        try:
            log = json.loads((d / "place/placer.log").read_text().strip().splitlines()[-1])
            tr = "; ".join(f"{t['setting']}:{t.get('value')}:{t.get('route_s')}s" for t in log["trials"] if t.get("value"))
        except Exception as e:
            tr = "log? " + repr(e)[:40]
        ends = []
        for s, m in opens:
            e = sorted({om.ref_of(k) for k in s})
            ends.append("/".join(f"{r}{'' if byref.get(r, {}).get('free') else '(fixed)'}" for r in e[:4]))
        rows.append(f"| {bid[:22]} | r{ri} | {len(opens)} opens | stranded ends: {', '.join(ends[:6])} | movable: "
                    f"{','.join(p['ref'] for p in cands) or '-'} | {tr[:230]} |")
out = R / "runs/builder/joint-search-v7"
out.mkdir(parents=True, exist_ok=True)
(out / "part1.md").write_text("# part 1 (stored js-v5 r1, r2)\n\n| board | run | opens | ends | movable | trials (value:route) |\n"
                              "|---|---|---|---|---|---|\n" + "\n".join(rows[:25]) + "\n")
print(len(rows), "rows")
