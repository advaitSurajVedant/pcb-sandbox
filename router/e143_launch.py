"""E143 launcher: arms of Freerouting settings (router/fr_keepout/e143_settings.py) on dev-v2 boards at each board's e13
budget, v40's flags, PCB_STAGES=1. Baseline: Referee's runs/autopsy/fr-keepout@v40-e13-c1/dev-v2-rs2/ (not rerun).
usage: e143_launch.py <arms comma list> [boards comma list|all|4l|2l] [parallel=2] [budget_s override]
arms: k25, k15 (E140: E136 plan + narrower take-back, then v40 at the board's budget; N dropped: it took back 65-68% on karabas/PSLab), e145 (learned plan, out runs/builder/e145/use/, boards karabas+ExG only), via300, via1000, dir10, planes, via120, combo (planes + via120), off (v40 exactly, for the 60 s dry).
Out: runs/e143/<arm>/<board id>/routed.kicad_pcb (+stages/, log.json). Prints JSON [[arm, board, budget, exit]].
Boards: 4l = ExG, Balthazar, PSLab; 2l = karabas, P8000, Aleste, 120-channel, NunchukRF, pwm-2420; all = both."""
import json, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from eval import budget
B4 = ["OpenHardwareExG_Shield_OpenHardwareExG_Shield", "kitspace_BalthazarKeyboard3-keycaps", "kitspace_PSLab"]
B2 = ["karabas-nano_karabas-nano-revB", "P8000_WDC_Emulator_P8000_WDC_Emulator", "Aleste-520EX_aleste",
      "kitspace_120-channel-test-board", "nunchuk_rf_hw_NunchukRF_V3", "pwm-2420-lus_pwm-2420-lus"]
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
ARMS = {"off": {}, "e148": {}, "e149": {"PCB_E136": "1", "PCB_E138_ARM": "A", "PCB_E140_ARM": "L"}, "via300": {"PCB_E143_VIA": "300"}, "via1000": {"PCB_E143_VIA": "1000"},
        "dir10": {"PCB_E143_DIR": "10"}, "planes": {"PCB_E143_PLANES": "1"},
        "k25": {"PCB_E136": "1", "PCB_E138_ARM": "A", "PCB_E140_ARM": "K"},    # E140 step 5: plan, take back top crossers to 25%
        "k15": {"PCB_E136": "1", "PCB_E138_ARM": "A", "PCB_E140_ARM": "K15"},  # same, to 15%
        "m15": {"PCB_E136": "1", "PCB_E138_ARM": "A", "PCB_E140_ARM": "M15"},  # E153: plan, take back lowest model probability to 15%
        "m72": {"PCB_E136": "1", "PCB_E138_ARM": "A", "PCB_E140_ARM": "M72"},
        "e155": {"PCB_E155": "1"},  # E155: the per-board pick (area per connection <= 16 mm2 -> plan K15, else v40)
        "e161": {"PCB_E161": "1"},  # E161: v40 at the e13 budget, then the plan in the rest of 2x that budget (PCB_E161_TOTAL_S set in run())
        "v40x2": {},                # E161 control: v40 alone, budget doubled in run()
        "seg": {"PCB_LEGALIZE_SEGMENTS": "1"},  # E156: legalize removes the later-laid item of a clearance pair only
        "e180m": {"PCB_E177": "model", "PCB_E177_K": "10", "PCB_WITH_RULES": "1"}, "e180p": {"PCB_E177": "plain", "PCB_E177_K": "10", "PCB_WITH_RULES": "1"},
        "e181p": {"PCB_E181_PLAN_ONLY": "1", "PCB_WITH_RULES": "1"},
        "e180m30": {"PCB_E177": "model", "PCB_WITH_RULES": "1"}, "e180off": {"PCB_WITH_RULES": "1"},
        "e177m": {"PCB_E177": "model"}, "e177p": {"PCB_E177": "plain"},  # E177: early layer change for the top 30 (model / plain guess); arms run at the e14 time like v40x2
        "via120": {"PCB_E143_VIA": "120"},
        "combo": {"PCB_E143_PLANES": "1", "PCB_E143_VIA": "120"}}


def run(job):
    arm, name, override = job
    bid = "pcbench__" + name
    b = override or budget.for_board("dev-v2-rs2", bid)["route_s"]
    w = root / "runs/e143" / (os.environ["E161_OUT"] + "-" + arm if os.environ.get("E161_OUT") else arm) / bid
    w.mkdir(parents=True, exist_ok=True)
    src = Path.home() / "pcb-data/pcbench" / name
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        if (src / ("unrouted" + ext)).exists():
            shutil.copyfile(src / ("unrouted" + ext), w / ("input" + ext))
    sf = root / "runs/structure-freeze/dev-v2-rs2" / bid   # E180: the scorer's prepared input (KiCad 9, layers, board rules), not the raw pcbench file
    if os.environ.get("E180_SF") and sf.is_dir() and not (arm == "e181p" and os.environ.get("E182_PLAN_RAW")):   # E182: the plan arm keeps the raw copy + rules-in (as in E181)
        for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
            if (sf / ("input" + ext)).exists():
                shutil.copyfile(sf / ("input" + ext), w / ("input" + ext))
    env = dict(os.environ, PCB_STAGES="1", **ARMS.get(arm, {}))
    tot = 2 * b
    if os.environ.get("E161_RATE6"):   # E161 step 4: total = the e14 budget (6 s per connection, 600..14400 s), v40 part keeps the e13 budget
        n = budget.for_board("dev-v2-rs2", bid)["required"]
        tot = min(14400.0, max(600.0, 6.0 * n))
    if arm in ("v40x2", "e177m", "e177p", "e180m", "e180p", "e180m30", "e180off", "e181p") or (arm == "off" and os.environ.get("E177_A")):
        b = tot
    if arm == "e161":
        env["PCB_E161_TOTAL_S"] = str(int(tot))
    if arm in ("e149", "m15", "m72") or (arm == "e148" and os.environ.get("PCB_E148_PLAN") == "e149"):  # E149: learned take-back; per-board probabilities, threshold fixed before the run
        env.update(PCB_PLAN_MARGIN_MM="0") if arm[0] == "m" else None
        env.update(PCB_E149_P=str(root / "runs/builder/e149" / ("p_" + name + ".json")),
                   PCB_E149_THR=str(json.load(open(root / "runs/builder/e149/thr.json"))["threshold"]))
    if arm == "e145":  # E145 use test: learned one-layer nets held to the plain pick via PCB_LAYER_PLAN_FILE
        w = root / "runs/builder/e145/use" / bid
        w.mkdir(parents=True, exist_ok=True)
        for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
            if (src / ("unrouted" + ext)).exists():
                shutil.copyfile(src / ("unrouted" + ext), w / ("input" + ext))
        pred = root / "runs/builder/e145" / ("pred_" + name + ".json")
        subprocess.run(["uv", "run", "python", "scripts/e145_plan.py", str(w / "input.kicad_pcb"), str(pred),
                        str(w / "plan.json")], cwd=root, check=True, stdout=subprocess.DEVNULL)
        env.update(PCB_LAYER_PLAN="1", PCB_LAYER_PLAN_FILE=str(w / "plan.json"))
    with open(w / "log.json", "w") as lo, open(w / "err.log", "w") as er:
        mod = "router.fr_keepout.e148_pick" if arm == "e148" else "router.fr_keepout"  # E148: both arms side by side
        r = subprocess.run(["uv", "run", "python", "-m", mod, str(w / "input.kicad_pcb"),
                            str(w / "routed.kicad_pcb"), str(int(b)), "0"] + FLAGS, cwd=root, env=env, stdout=lo, stderr=er)
    return arm, bid, int(b), r.returncode


if __name__ == "__main__" and sys.argv[1] == "--jobs":
    # --jobs <file.json> <parallel> [budget override]: list of [arm, board]; one pool, longest budget first
    pairs = json.load(open(sys.argv[2]))
    par = int(sys.argv[3])
    ov = float(sys.argv[4]) if len(sys.argv) > 4 else 0
    jobs = [(a, n, ov) for a, n in pairs]
    jobs.sort(key=lambda j: -(j[2] or budget.for_board("dev-v2-rs2", "pcbench__" + j[1])["route_s"]))
    with ThreadPoolExecutor(par) as ex:
        print(json.dumps(list(ex.map(run, jobs))))
elif __name__ == "__main__":
    arms = sys.argv[1].split(",")
    sel = sys.argv[2] if len(sys.argv) > 2 else "all"
    boards = {"4l": B4, "2l": B2, "all": B4 + B2}.get(sel) or sel.split(",")
    par = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    ov = float(sys.argv[4]) if len(sys.argv) > 4 else 0
    jobs = [(a, n, ov) for n in boards for a in arms]
    with ThreadPoolExecutor(par) as ex:
        print(json.dumps(list(ex.map(run, jobs))))
