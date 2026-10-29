"""E208 step 1 (informational): 3 boards x 3 arms, full e14 routes. arms: a = v40 pinned (da9944fc archive),
b = today's tree no switches, c = today's tree PCB_E190=1. -> runs/builder/e208/arms-r<run>.json
usage: e208_arms.py <run number> [pool=4] [arms=a,b,c] [boards substr comma list]"""
import json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
PY = str(ROOT / ".venv/bin/python")
SRC = ROOT / "runs/eval/fr-keepout@v40-e14-c1/dev-v2-rs2"
BOARDS = ["pcbench__beast-phat_beast-phat", "pcbench__deskbot_breakout", "pcbench__kitspace_flypi"]
TREES = {"a": ROOT / "runs/wt/e208-v40", "b": ROOT, "c": ROOT}
ENVX = {"a": {}, "b": {}, "c": {"PCB_E190": "1"}}
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
OUT = ROOT / "runs/builder/e208"


def job(j):
    arm, b, k = j
    w = OUT / f"{b[9:]}-{arm}{k}"
    w.mkdir(parents=True, exist_ok=True)
    for e in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        if (SRC / b / "s0" / ("input" + e)).exists():
            shutil.copyfile(SRC / b / "s0" / ("input" + e), w / ("input" + e))
    bud = json.loads((SRC / b / "s0/cpu.json").read_text().splitlines()[0])["cmd"]
    bud = [x for x in bud if x.isdigit()][0]
    env = {x: y for x, y in os.environ.items() if not x.startswith("PCB_")}
    env.update(ENVX[arm])
    t = time.time()
    with open(w / "log.json", "w") as lo, open(w / "err.log", "w") as er:
        r = subprocess.run([PY, "-m", "router.fr_keepout", str(w / "input.kicad_pcb"), str(w / "routed.kicad_pcb"), bud, "0"] + FLAGS,
                           cwd=TREES[arm], env=env, stdout=lo, stderr=er)
    res = {"arm": arm, "board": b[9:], "run": k, "rc": r.returncode, "runtime_s": round(time.time() - t, 1)}
    try:
        from eval import drc, metrics
        for e in (".kicad_pro", ".kicad_dru"):
            if (w / ("input" + e)).exists():
                shutil.copyfile(w / ("input" + e), w / ("routed" + e))
        d = drc.run(w / "routed.kicad_pcb", rules_from=w / "input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
        types = {}
        for v in d["report"].get("violations", []):
            types[v.get("type")] = types.get(v.get("type"), 0) + 1
        res.update(shorts=d["shorts"], opens=d["unconnected"], errors=d["errors"], types=types)
        lg = json.loads([l for l in (w / "log.json").read_text().splitlines() if l.strip()][-1])
        res["widened"] = lg.get("ses_widened")
        res["reroute"] = lg.get("reroute")
        res["legalize"] = lg.get("legalize", {}).get("history")
    except Exception as ex:
        res["err"] = repr(ex)[:200]
    return res


if __name__ == "__main__":
    k = int(sys.argv[1])
    pool = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    arms = (sys.argv[3] if len(sys.argv) > 3 else "a,b,c").split(",")
    sel = sys.argv[4].split(",") if len(sys.argv) > 4 else [""]
    jobs = [(a, b, k) for b in BOARDS if any(s in b for s in sel) for a in arms]
    OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(pool) as ex:
        res = list(ex.map(job, jobs))
    (OUT / f"arms-r{k}-{''.join(arms)}.json").write_text(json.dumps(res, indent=1, default=str))
    for r in res:
        print(r["arm"], r["board"][:10], r["run"], r.get("shorts"), r.get("opens"), r.get("errors"), r.get("types"), r["runtime_s"])
