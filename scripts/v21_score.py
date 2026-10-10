"""pcb-3yu step 2 C: score pre_fallback / pre_cleanup / routed of routed boards, evaluator's tiers with the
30-round cap lifted (informational), plus the prune-loop replay (scripts/prune_loop.py) for the own/Freerouting split.

usage: python3 scripts/v21_score.py <board folder> ...        (boards under runs/builder/v21-step2/; resumable)
       python3 scripts/v21_score.py --one <board pcb> <input pcb> <origin pcb> <out score.json>
Writes <board>/score-<variant>.json. Variants: pre_fallback, pre_cleanup (if the fallback added copper), routed.
"""
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "runs/builder/v21-step2"
CORES = "8-15,24-31"


def one(board, inp, origin, out):
    sys.path.insert(0, str(ROOT))
    os.sched_setaffinity(0, set(range(8, 16)) | set(range(24, 32)))
    from eval import metrics
    metrics.MAX_PRUNE_ROUNDS = 200
    t0 = time.monotonic()
    rec: dict = {"board": board}
    try:
        res = metrics.tiers(inp, board)
        d = res["detail"]
        rec.update({k: res.get(k) for k in ("T0_integrity_ok", "T1_shorts", "T2_legal_completion", "T3_drc_errors",
                                            "T5_vias", "flags")})
        rec.update({"prune_rounds": d.get("prune_rounds"), "deleted_copper": d.get("deleted_copper"),
                    "error": d.get("error"), "unconnected_legal": d.get("unconnected_legal"),
                    "integrity": d.get("integrity")})
    except Exception as e:  # noqa: BLE001
        rec["error"] = f"{type(e).__name__}: {str(e)[:200]}"
    jl = Path(out).with_suffix(".prune.jsonl")
    p = subprocess.run([sys.executable, str(ROOT / "scripts/prune_loop.py"), board, inp, str(jl), origin,
                        "--max-rounds", "200", "--max-s", "240"], capture_output=True, text=True, cwd=ROOT)
    try:
        rec["loop"] = json.loads([ln for ln in p.stdout.splitlines() if ln.startswith("{")][-1])
    except Exception:  # noqa: BLE001
        rec["loop"] = {"error": p.stderr[-300:]}
    rec["s"] = round(time.monotonic() - t0, 1)
    Path(out).write_text(json.dumps(rec, default=str))


def job(args):
    board, variant = args
    d = OUT / board
    src = d / "routed.kicad_pcb" if variant == "routed" else d / "keep" / f"{variant}.kicad_pcb"
    out = d / f"score-{variant}.json"
    if out.exists() or not src.exists():
        return None
    subprocess.run(["taskset", "-c", CORES, sys.executable, __file__, "--one", str(src), str(d / "input.kicad_pcb"),
                    str(d / "keep" / "pre_fallback.kicad_pcb"), str(out)], cwd=ROOT)
    return str(out.relative_to(ROOT))


def main():
    if sys.argv[1] == "--one":
        one(*sys.argv[2:6])
        return
    jobs = [(b, v) for b in sys.argv[1:] for v in ("pre_fallback", "pre_cleanup", "routed")]
    with ThreadPoolExecutor(max_workers=4) as ex:
        done = [r for r in ex.map(job, jobs) if r]
    print(json.dumps({"scored": len(done)}))


if __name__ == "__main__":
    main()
