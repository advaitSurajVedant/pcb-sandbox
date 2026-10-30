"""E231 job: route ExG and pwm-2420-lus with Router v40 + PCB_NECK_WALLED=1 (the walled Power nets at the board's narrowest class
width), then DRC + autopsy per board. usage: e231_job.py [--arms on,off] [--out runs/builder/e231]
Launch: tools/gpu-run e231 uv run python router/e231_job.py   (both boards in parallel; the "off" arm is only run when asked)
Reuses router/e227_job.py (FLAGS, sh, summarize); does not change it."""
import json
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "router"))
import e227_job as E  # noqa: E402

BOARDS = {"exg": "OpenHardwareExG_Shield_OpenHardwareExG_Shield", "pwm": "pwm-2420-lus_pwm-2420-lus"}


def one(w, arm, out):
    import os
    from collections import Counter
    from eval import budget
    bid = "pcbench__" + BOARDS[w]
    src = ROOT / f"runs/structure-freeze/dev-v2-rs2/{bid}"
    d = out / f"{w}-{arm}"
    d.mkdir(parents=True, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        if (src / f"input{ext}").exists():
            shutil.copyfile(src / f"input{ext}", d / f"input{ext}")
    bud = min(14400.0, max(600.0, 6.0 * budget.for_board("dev-v2-rs2", bid)["required"]))
    env = dict(os.environ, PCB_STAGES="1", PCB_WITH_RULES="1", PCB_E190="1", E161_OUT="e231",
               PCB_NECK_WALLED="1" if arm == "on" else "0")
    t1 = time.time()
    with open(d / "log.json", "w") as lo, open(d / "err.log", "w") as er:
        p = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(d / "input.kicad_pcb"),
                            str(d / "routed.kicad_pcb"), str(int(bud)), "0"] + E.FLAGS, cwd=ROOT, env=env, stdout=lo, stderr=er)
    res = dict(board=w, arm=arm, budget_s=int(bud), route_s=round(time.time() - t1, 1), exit=p.returncode)
    if (d / "routed.kicad_pcb").exists():
        E.sh([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "--output",
              str(d / "drc.json"), str(d / "routed.kicad_pcb")], timeout=900)
        E.sh(["python3", "tools/autopsy.py", "board", str(d / "routed.kicad_pcb"), "--input", str(d / "input.kicad_pcb"),
              "--json", str(d / "autopsy.json")], timeout=900)
        try:
            a = json.load(open(d / "autopsy.json"))
            res["opens"], res["causes"] = a["opens"], a["classes"]
        except Exception as e:
            res["autopsy_err"] = str(e)[:80]
        try:
            res["drc"] = dict(Counter(v["type"] for v in json.load(open(d / "drc.json"))["violations"]))
        except Exception as e:
            res["drc_err"] = str(e)[:80]
        try:
            res["neck"] = json.loads(Path(d / "log.json").read_text().strip().splitlines()[-1]).get("neck_walled")
        except Exception:
            pass
    (d / "run.json").write_text(json.dumps(res, indent=1))
    return res


def main():
    a = sys.argv[1:]
    arms = a[a.index("--arms") + 1].split(",") if "--arms" in a else ["on"]
    out = Path(a[a.index("--out") + 1]) if "--out" in a else ROOT / "runs/builder/e231"
    todo = [(w, arm) for w in BOARDS for arm in arms]
    allres = []
    with ThreadPoolExecutor(len(todo)) as ex:
        for r in ex.map(lambda t: one(*t, out), todo):
            allres.append(r)
            print(json.dumps(r), flush=True)
    (out / "summary.json").write_text(json.dumps(allres, indent=1))
    rows = ["| board | arm | opens | causes | DRC | route s |", "|---|---|---|---|---|---|"]
    for r in allres:
        rows.append(f"| {r['board']} | {r['arm']} | {r.get('opens')} | {r.get('causes')} | {r.get('drc')} | {r.get('route_s')} |")
    (out / "table.md").write_text("\n".join(rows) + "\n")


if __name__ == "__main__":
    main()
