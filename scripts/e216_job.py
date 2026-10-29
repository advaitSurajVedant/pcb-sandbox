"""E216 full-route job: bundle-first full route on karabas-nano and P8000.
Each run: core trunk mode (trunk.py --inner 1 --c1 1 --sv 1 --minseg --lock [--trunkonly]) lays the bundles and fixes
their wires -> Router v40 (router.fr_keepout, e14 time plan, PCB_STAGES=1, PCB_E190=1) routes the rest -> DRC, autopsy,
bundle score. Arms: ALL (every laid bundle wire fixed) and TRUNK (rescued single wires left unlocked).
usage: e216_job.py [--dry] [--jobs 3] [--out runs/builder/e216]
Launch: tools/gpu-run e216full uv run python scripts/e216_job.py --jobs 3
Per run output: <out>/<board>_<arm>_<n>/{input,routed}.kicad_pcb, core.json, drc.json, autopsy.json, bundles.json, run.json"""
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
E9 = ROOT / "runs/builder/e209"
BOARDS = {
    "k": dict(bid="pcbench__karabas-nano_karabas-nano-revB", inp=E9 / "rib/input.kicad_pcb",
              plan=E9 / "pcbench__karabas-nano_karabas-nano-revB/plan.json", runs=2),
    "p": dict(bid="pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator",
              inp=ROOT / "runs/structure-freeze/dev-v2-rs2/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator/input.kicad_pcb",
              plan=E9 / "pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator/plan.json", runs=1),
}
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
CORE = ["--inner", "1", "--c1", "1", "--sv", "1", "--minseg", "--lock"]
ARMS = {"ALL": CORE, "TRUNK": CORE + ["--trunkonly"]}


def sh(cmd, **kw):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, **kw)


def one(w, arm, n, out, dry):
    b = BOARDS[w]
    d = out / f"{w}_{arm}_{n}"
    d.mkdir(parents=True, exist_ok=True)
    res = dict(board=b["bid"], arm=arm, n=n)
    t0 = time.time()
    r = sh(["/usr/bin/python3", "router/core/trunk.py", str(b["inp"]), str(b["plan"]), str(d / "input.kicad_pcb"),
            str(d / "core.json")] + ARMS[arm])
    if r.returncode:
        res["error"] = "core: " + r.stderr[-300:]
        return res
    res["core"] = json.loads(r.stdout.strip().splitlines()[-1])
    res["core_s"] = round(time.time() - t0, 1)
    if dry:
        return res
    from eval import budget
    bud = min(14400.0, max(600.0, 6.0 * budget.for_board("dev-v2-rs2", b["bid"])["required"]))
    env = dict(os.environ, PCB_STAGES="1", PCB_WITH_RULES="1", PCB_E190="1", E161_OUT="e216")
    t1 = time.time()
    with open(d / "log.json", "w") as lo, open(d / "err.log", "w") as er:
        p = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(d / "input.kicad_pcb"),
                            str(d / "routed.kicad_pcb"), str(int(bud)), "0"] + FLAGS, cwd=ROOT, env=env, stdout=lo, stderr=er)
    res.update(budget_s=int(bud), route_s=round(time.time() - t1, 1), exit=p.returncode)
    if not (d / "routed.kicad_pcb").exists():
        return res
    plain = d / "plain_input.kicad_pcb"
    shutil.copyfile(b["inp"], plain)
    for ext in (".kicad_pro", ".kicad_dru"):
        s = b["inp"].with_suffix(ext)
        if s.exists():
            shutil.copyfile(s, plain.with_suffix(ext))
    sh([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "--output",
        str(d / "drc.json"), str(d / "routed.kicad_pcb")], timeout=900)
    sh(["python3", "tools/autopsy.py", "board", str(d / "routed.kicad_pcb"), "--input", str(plain), "--json",
        str(d / "autopsy.json")], timeout=900)
    sh(["python3", "tools/autopsy.py", "bundles", str(plain), "--routed", str(d / "routed.kicad_pcb"),
        "--json", str(d / "bundles.json")], timeout=900)
    return res


def main():
    a = sys.argv[1:]
    dry = "--dry" in a
    jobs = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 3
    out = Path(a[a.index("--out") + 1]) if "--out" in a else ROOT / "runs/builder/e216"
    if dry:
        out = out / "dry"
    todo = [(w, arm, n) for w in "kp" for arm in ARMS for n in range(1 if dry else BOARDS[w]["runs"])]
    if dry:
        todo = [t for t in todo if t[0] == "p"][:1]
    allres = []
    with ThreadPoolExecutor(jobs) as ex:
        for r in ex.map(lambda t: one(*t, out, dry), todo):
            allres.append(r)
            print(json.dumps({k: v for k, v in r.items() if k != "core"}), flush=True)
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps(allres, indent=1))


if __name__ == "__main__":
    main()
