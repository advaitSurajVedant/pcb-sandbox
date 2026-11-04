"""E344 GPU job: train the fan-out net for both targets in series (ribbon, exit); best-val checkpoint each.
usage: tools/gpu-run e344-train uv run python router/learn/e344_job.py --steps 6000 --eval-every 500
Writes <out-dir>/<target>.pt and <out-dir>/summary.json."""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from router.learn.e344_fanout import train


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="runs/builder/e344/data")
    ap.add_argument("--out-dir", default="runs/builder/e344/job")
    ap.add_argument("--steps", type=int, default=6000)
    ap.add_argument("--eval-every", type=int, default=500)
    ap.add_argument("--max-samples", type=int, default=None)
    ap.add_argument("--device", default=None)
    a = ap.parse_args()
    import torch
    dev = a.device or ("cuda" if torch.cuda.is_available() else "cpu")
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    res = []
    for tg in ("ribbon", "exit"):
        res.append(train(a.data, out / (tg + ".pt"), tg, a.steps, max_samples=a.max_samples, device=dev, eval_every=a.eval_every))
        (out / "summary.json").write_text(json.dumps(res, indent=1))
    print(json.dumps([{k: r[k] for k in ("target", "best_step", "eval", "loss_first25", "loss_last25")} for r in res]))


if __name__ == "__main__":
    main()
