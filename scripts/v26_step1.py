"""pcb-4mam step 1: control + repair on v25's stored routed boards of the targets (no new route).

usage: python3 scripts/v26_step1.py [board id ...]   (default: the 5 targets)
Pinned to CPUs 0-7,16-23. Per board: control = metrics.tiers(case input, stored routed) (must equal the Referee's r1
row), then repair.repair(copy) scored by the same call. Writes runs/builder/pcb-4mam/step1/table.json (informational).
"""
import json
import os
import shutil
import sys
import time
from pathlib import Path

os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from eval import metrics, rs_cases  # noqa: E402
from eval.suites import build  # noqa: E402
from router.fr_keepout import repair  # noqa: E402

TARGETS = ["pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc", "pcbench__kitspace_RPi_shield", "pcbench__kitspace_flypi",
           "pcbench__mppt-2420-hc_mppt-2420-hc", "pcbench__ThinkerShield_ThinkerShield"]
R1 = ROOT / "runs/eval/fr-keepout@v25-e9-r1/dev-v2-rs"
S1 = ROOT / "runs/builder/pcb-4mam/step1"
REPAIR_S = float(os.environ.get("REPAIR_S", "150"))


def key(t):
    d = t["detail"]
    rj = d.get("required_joins") or {}
    return (t["T1_shorts"], (rj.get("all") or 0) - (rj.get("made") or 0), t["T3_drc_errors"])


def main():
    ids = sys.argv[1:] or TARGETS
    suite = build.manifest_path(rs_cases.resolve("dev-v2-rs"))
    cases = {c["id"]: c for c in rs_cases.cases(suite, S1 / "cases")}
    rows = {}
    tf = S1 / "table.json"
    if tf.exists():
        rows = {r["board"]: r for r in json.loads(tf.read_text())}
    for bid in ids:
        c = cases[bid]
        src = Path(c["input"])
        d = S1 / bid
        d.mkdir(parents=True, exist_ok=True)
        stored = R1 / bid / "s0"
        routed = d / "routed.kicad_pcb"
        shutil.copyfile(stored / "routed.kicad_pcb", routed)
        for ext in (".kicad_pro", ".kicad_dru"):
            shutil.copyfile(stored / f"routed{ext}" if (stored / f"routed{ext}").exists() else src.with_suffix(ext),
                            routed.with_suffix(ext))
        sc = lambda p: key(metrics.tiers(src, p, reference=c.get("reference")))  # noqa: E731
        t0 = time.monotonic()
        before = sc(routed)
        row = {"board": bid, "before": before, "control_s": round(time.monotonic() - t0, 1)}
        ref = [json.loads(ln) for ln in open(R1 / "results.jsonl") if bid in ln][0]["tiers"]
        row["referee_r1"] = key(ref)
        row["route_s"] = ref.get("T5_runtime_s")
        work = d / "work"
        work.mkdir(exist_ok=True)
        t1 = time.monotonic()
        info = repair.repair(routed, src, work, time.monotonic() + REPAIR_S, score_fn=sc)
        row["repair_s"] = round(time.monotonic() - t1, 1)
        row["after"] = info["after"]
        row["stages"] = info["stages"]
        rows[bid] = row
        tf.write_text(json.dumps(list(rows.values()), indent=1, default=list))
        print(json.dumps({k: row[k] for k in ("board", "referee_r1", "before", "after", "repair_s")}), flush=True)


main()
