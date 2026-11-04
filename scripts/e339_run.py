"""E339 launcher: uv run python scripts/e339_run.py <board short> <M|R|N> [win_mm=2.0] [job_cap_s=200]
Window finisher on the champion's (v57 run 2) saved routed board. Writes runs/builder/e339/step1/<board>-<arm>/info.json
and prints one JSON line."""
import json
import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, "tools")
from router.learn.viaspot import finisher as F  # noqa: E402

RUN = "fr-keepout@v57-e14-c2"
AUT = Path("runs/autopsy") / RUN / "dev-v2-rs2"
EV = Path("runs/eval") / RUN / "dev-v2-rs2"
NAMES = {"pslab": "pcbench__kitspace_PSLab", "120": "pcbench__kitspace_120-channel-test-board",
         "balth": "pcbench__kitspace_BalthazarKeyboard3-keycaps",
         "exg": "pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield",
         "pwm": "pcbench__pwm-2420-lus_pwm-2420-lus", "karabas": "pcbench__karabas-nano_karabas-nano-revB",
         "aleste": "pcbench__Aleste-520EX_aleste"}


def main():
    short, arm = sys.argv[1], sys.argv[2]
    win = sys.argv[3] if len(sys.argv) > 3 else "2.0"
    cap = float(sys.argv[4]) if len(sys.argv) > 4 else 200.0
    F.apply_e339(win)
    bid = NAMES[short]
    d = json.load(open(AUT / (bid + ".json")))
    budget = d["runtime_s"]
    job = min(0.10 * budget, cap)
    s0 = EV / bid / "s0"
    work = Path("runs/builder/e339/step1").resolve() / f"{short}-{arm}"
    info = F.finish(s0 / "routed.kicad_pcb", s0 / "fr-work/input.kicad_pcb", s0 / "fr-work/board.kicad_pcb",
                    work, arm, job, 0, None)
    info.update(board=short, win=float(win), budget_s=round(budget), job_s=round(job), opens_total_before=d["opens"])
    (work / "info.json").write_text(json.dumps(info, indent=1, default=str))
    print(json.dumps({k: v for k, v in info.items() if k != "site_list"}, default=str))


main()
