"""pcb-mh3e: list boards whose stored router record shows the grid was called (fallback.batches not empty).
Writes runs/builder/grid-v23/boards.json = [{suite, board, dir, before, after, n_batches, stopped}]; prints counts."""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]
ROOTS = {"dev-v2": (R / "runs/eval/fr-keepout@v22-e7-c1/dev-v2", "s0"),
         "place-v2": (R / "runs/eval/placement-v4-place-v2-e7-r1/place-v2", "")}
out = []
miss = []
for suite, (root, sub) in ROOTS.items():
    for bd in sorted(p for p in root.iterdir() if p.is_dir()):
        d = bd / sub if sub else bd
        log = next((d / n for n in ("candidate.log", "router.log", "stdout.txt") if (d / n).exists()), None)
        if log is None:
            miss.append(f"{suite}/{bd.name}")
            continue
        recs = [x for x in log.read_text(errors="replace").splitlines() if x.startswith("{")]
        try:
            rec = json.loads(recs[-1])
        except Exception:  # noqa: BLE001
            miss.append(f"{suite}/{bd.name}")
            continue
        fb = rec.get("fallback") or {}
        if fb.get("batches"):
            out.append({"suite": suite, "board": bd.name, "dir": str(d.relative_to(R)), "before": fb.get("before"),
                        "after": fb.get("after"), "n_batches": len(fb["batches"]), "stopped": fb.get("stopped")})
o = R / "runs/builder/grid-v23"
o.mkdir(parents=True, exist_ok=True)
(o / "boards.json").write_text(json.dumps(out, indent=1))
print(json.dumps({"dev-v2": sum(x["suite"] == "dev-v2" for x in out), "place-v2": sum(x["suite"] == "place-v2" for x in out),
                  "no_record": miss[:10], "n_no_record": len(miss)}))
