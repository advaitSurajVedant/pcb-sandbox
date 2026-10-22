"""pcb-ldt0 step 6 job: v34's e10 registered command (router/candidates/fr-keepout.json v34 = the v37 flags minus
--dangling-clean; 600 s a board, seed 0) plus --bundle-order --fr-bundle-first --group-source same_part, on the 14
val boards of dev-v2. --jobs 4, pinned to CPUs 0-7,16-23 (the Referee's job holds 8-15,24-31). Scores each board with
eval's code read-only. Informational (builder numbers). Output: runs/builder/pcb-ldt0/step6/{rows.jsonl,structure.json}.
Run: tools/gpu-run ldt0-step6 uv run python router/ldt0_step6_job.py [--jobs 4] [--budget 600] [--only <substr>]"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "runs/builder/pcb-ldt0/step6"
STORED = ROOT / "runs/eval/fr-keepout@v34-e10-r1/dev-v2-rs2"
RULES = ROOT / "eval/suites/rs/dev-v2-rs2"
BOARDS = ["4_digit_hex_display_4_digit_display", "AmpOne_dev-AmpOne", "NRC2016_usb_sio",
          "P8000_WDC_Emulator_P8000_WDC_Emulator", "ThinkerShield_ThinkerShield", "beast-phat_beast-phat",
          "deskbot_breakout", "karabas-nano_karabas-nano-revB", "kitspace_PIS", "kitspace_flypi",
          "kitspace_tt_nano_HAT_b1", "mechkeys_lfk78-jtag", "nunchuk_rf_hw_NunchukRF_V3", "rotorcontrol_nanomount"]
V34 = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal"]
ON = ["--bundle-order", "--fr-bundle-first", "--group-source", "same_part"]


def find_board(short):
    hits = [d.name for d in STORED.iterdir() if d.name.endswith(short)]
    return hits[0]


def route(b, budget):
    d = OUT / "boards" / b / "s0"
    d.mkdir(parents=True, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        shutil.copyfile(STORED / b / "s0" / ("input" + ext), d / ("input" + ext))
    for f in RULES.joinpath(b).iterdir():
        if f.name not in ("input.kicad_pcb", "input.kicad_pro", "input.kicad_dru"):
            shutil.copyfile(f, d / f.name)
    cmd = ["uv", "run", "python", "-m", "router.fr_keepout", str(d / "input.kicad_pcb"), str(d / "routed.kicad_pcb"),
           str(budget), "0"] + V34 + ON
    (d / "cmd.txt").write_text(" ".join(cmd))
    t = time.time()
    with open(d / "candidate.log", "w") as f:
        subprocess.run(cmd, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)
    return b, round(time.time() - t, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--budget", type=float, default=600)
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    ids = [b for b in map(find_board, BOARDS) if a.only in b]
    (OUT / "boards").mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(a.jobs) as ex:
        times = dict(ex.map(lambda b: route(b, a.budget), ids))
    from eval import metrics
    rows = []
    for b in ids:
        d = OUT / "boards" / b / "s0"
        try:
            t = metrics.tiers(d / "input.kicad_pcb", d / "routed.kicad_pcb", times[b])
            rows.append({"board": b, "seed": 0, "status": "ok", "runtime_s": times[b], "tiers": t})
        except Exception as e:  # noqa: BLE001
            rows.append({"board": b, "seed": 0, "status": "error", "runtime_s": times[b], "err": str(e)[:200]})
    with open(OUT / "boards" / "results.jsonl", "w") as f:
        f.writelines(json.dumps(r, default=str) + "\n" for r in rows)
    from scoreboard.tools import structure_score
    structure_score.main(["--run-dir", str(OUT.relative_to(ROOT) / "boards"), "--rules-dir", str(RULES.relative_to(ROOT)),
                          "--out", str(OUT.relative_to(ROOT) / "structure.json")])
    st = json.loads((OUT / "structure.json").read_text())["boards"]
    with open(OUT / "rows.jsonl", "w") as f:
        for r in rows:
            t = r.get("tiers") or {}
            s = (st.get(r["board"]) or {}).get("ratio") or {}
            f.write(json.dumps({"board": r["board"], "clean": t.get("clean_pass"), "T2": t.get("T2_legal_completion"),
                                "opens": (t.get("detail") or {}).get("unconnected_legal"), "T3": t.get("T3_drc_errors"),
                                "runtime_s": r["runtime_s"], "structure_ratio": s}) + "\n")
    print(json.dumps({"boards": len(rows), "clean": sum(1 for r in rows if (r.get("tiers") or {}).get("clean_pass"))}))


if __name__ == "__main__":
    main()
