"""pcb-s3wl PART 2 fast loop: the switch's own code path (pour.power_pour) on the Referee's stored v37 r1 routes.
No routing. Builder numbers, informational. Usage: s3wl_part2.py <board-folder>...  -> runs/builder/pcb-s3wl/part2/<board>.json
Run with tools/q uv run python (pinned to CPUs 0-7,16-23)."""
import json
import os
import shutil
import sys
import time
from pathlib import Path

ROOT = Path("/home/advait/pcb-sandbox")
sys.path.insert(0, str(ROOT))
os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
EV = ROOT / "runs/eval/fr-keepout@v37-e10-r1/dev-v2-rs2"
RS = ROOT / "eval/suites/rs/dev-v2-rs2"
OUT = ROOT / "runs/builder/pcb-s3wl/part2"


def tiers(inp, routed):
    from eval import metrics
    r = metrics.tiers(inp, routed)
    d = r["detail"]
    rj = d["required_joins"]
    return {"opens": d["unconnected_legal"], "joins_missing": rj["suite_nets"] - rj["made"], "errors": r["T3_drc_errors"],
            "shorts": r["T1_shorts"], "integrity": r["T0_integrity_ok"],
            "integ_diffs": None if r["T0_integrity_ok"] else d["integrity"]["first_diffs"][:3], "clean": r["clean_pass"]}


def main(b):
    from router.fr_keepout import pour
    d = OUT / b
    d.mkdir(parents=True, exist_ok=True)
    for f in RS.glob(f"{b}/input.*"):
        shutil.copy(f, d / f.name)
    shutil.copy(EV / b / "s0/input.kicad_pcb", d / "input.kicad_pcb")
    routed = d / "routed.kicad_pcb"
    shutil.copy(EV / b / "s0/routed.kicad_pcb", routed)
    for ext in (".kicad_pro", ".kicad_dru"):
        shutil.copy(d / ("input" + ext), routed.with_suffix(ext))
    before = tiers(d / "input.kicad_pcb", routed)
    raw = routed.read_bytes()
    t0 = time.monotonic()
    info = pour.power_pour(routed, d / "input.kicad_pcb", time.monotonic() + 300)
    secs = round(time.monotonic() - t0, 1)
    after = tiers(d / "input.kicad_pcb", routed)
    rec = {"board": b, "before": before, "after": after, "pour": info, "pass_s": secs, "bytes_changed": routed.read_bytes() != raw}
    (OUT / f"{b}.json").write_text(json.dumps(rec, indent=1))
    print(b[:40], "opens", before["opens"], "->", after["opens"], "err", before["errors"], "->", after["errors"],
          "shorts", after["shorts"], "kept", info["kept"], "s", secs, "changed", rec["bytes_changed"])


if __name__ == "__main__":
    for b in sys.argv[1:]:
        try:
            main(b)
        except Exception as e:
            print(b[:40], "ERROR", repr(e)[:200])
