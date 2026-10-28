"""E187 step 1 (informational): continue the fallback past the old 60-try cap on the post-fallback boards of e14."""
import json, os, shutil, sys, time
from multiprocessing import Pool
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
RUN = ROOT / "runs/eval/fr-keepout@v40-e14-c1/dev-v2-rs2"
BOARDS = {"120-channel": ("pcbench__kitspace_120-channel-test-board", 329.0),
          "PSLab": ("pcbench__kitspace_PSLab", 388.0)}


def one(name):
    os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
    from router.fr_keepout import fallback
    from eval import drc, metrics
    d, left = BOARDS[name]
    src = RUN / d / "s0"
    w = ROOT / "runs/e187" / name
    shutil.rmtree(w, ignore_errors=True)
    w.mkdir(parents=True)
    for suf in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        shutil.copy(src / ("routed" + suf), w / ("routed" + suf))
        shutil.copy(src / ("input" + suf), w / ("input" + suf))
    inp = w / "input.kicad_pcb"
    fallback.PROGRESS_LOOP = True
    fallback.MAX_TRIES = 8          # one seed batch (an empty history stops the progress loop); all tries are past the old cap
    t0 = time.monotonic()
    info = fallback.fallback(w / "routed.kicad_pcb", inp, t0 + left)
    r = drc.run(w / "routed.kicad_pcb", rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
    info.pop("batches", None)
    return name, {"replay_s": round(time.monotonic() - t0, 1), "left_given_s": left, "info": info,
                  "final_unconnected": r["unconnected"]}


if __name__ == "__main__":
    with Pool(2) as p:
        res = dict(p.map(one, list(BOARDS)))
    Path(ROOT / "runs/e187/replay.json").write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps({k: [v["info"].get("before"), v["info"].get("after"), v["info"].get("tried"),
                          v["info"].get("added"), v["info"].get("stopped"), v["replay_s"]] for k, v in res.items()}))
