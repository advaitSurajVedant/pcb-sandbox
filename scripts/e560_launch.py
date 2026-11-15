"""E560: Balthazar, v71 pipeline, Freerouting via cost arms. usage: uv run python scripts/e560_launch.py [--dirs-only] [--arms D,H,Q] [--runs 3] [--budget S]
Arms: D default (no switch), H via 25, Q via 12 (PCB_E143_VIA). Writes runs/builder/e560/{dirs.json,table.json}."""
import json, os, subprocess, sys, shutil
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "router/escape"))
BID = "pcbench__kitspace_BalthazarKeyboard3-keycaps"
SRC = ROOT / "runs/eval/fr-keepout@v71-e14-q1/dev-v2-rs2" / BID / "s0"
DESIGNER = ROOT / "runs/fixtures/kitspace_BalthazarKeyboard3-keycaps/raw.kicad_pcb"
OUT = ROOT / ("runs/builder/e560/v72" if "V" in sys.argv[sys.argv.index("--arms") + 1:][:1] else "runs/builder/e560")
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
ARMS = {"D": {}, "H": {"PCB_E143_VIA": "25"}, "Q": {"PCB_E143_VIA": "12"}, "V": {}}


def arg(n, d):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d


def autopsy_mod():
    import importlib.util
    sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def dirs():
    import e205_dirs as E
    au = autopsy_mod()
    res = {}
    for name, p in (("designer", DESIGNER), ("v71", SRC / "routed.kicad_pcb")):
        s, nv, mm = E.shares(au, p)
        res[name] = dict(shares=s, vias=nv, track_mm=mm)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "dirs.json").write_text(json.dumps(res, indent=1))
    return res


def one(job):
    arm, k, budget, cpus = job
    w = OUT / "job" / f"{arm}{k}"
    w.mkdir(parents=True, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        shutil.copyfile(SRC / ("input" + ext), w / ("input" + ext))
    env = dict(os.environ, PCB_STAGES="1", PCB_FIN_STATIC="1", PCB_E190="1", PCB_E329="1",
               E329_PLAN_DIR=str(ROOT / "data/trunks"), **ARMS[arm])
    res = dict(arm=arm, seed=k, dir=str(w.relative_to(ROOT)), budget_s=int(budget))
    cmd = ["taskset", "-c", cpus, "uv", "run", "python", "-m", ("router.fr_keepout.v72" if arm == "V" else "router.fr_keepout.v71"), str(w / "input.kicad_pcb"),
           str(w / "routed.kicad_pcb"), str(int(budget)), str(k)] + FLAGS
    with open(w / "log.json", "w") as lo, open(w / "err.log", "w") as er:
        res["exit"] = subprocess.run(cmd, cwd=ROOT, env=env, stdout=lo, stderr=er).returncode
    routed = w / "routed.kicad_pcb"
    if not routed.exists():
        res["error"] = "no routed board"
        return res
    subprocess.run(["uv", "run", "python", "tools/autopsy.py", "board", str(routed), "--input", str(SRC / "input.kicad_pcb"),
                    "--designer", str(DESIGNER), "--json", str(w / "autopsy.json")], cwd=ROOT, capture_output=True)
    try:
        au = json.loads((w / "autopsy.json").read_text())
        res["opens"] = au["opens"]
        res["causes"] = dict(Counter(o["class"] for o in au["list"]))
    except Exception as e:
        res["autopsy_error"] = repr(e)[:120]
    subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "--output",
                    str(w / "drc.json"), str(routed)], cwd=ROOT, capture_output=True)
    try:
        c = Counter(v["type"] for v in json.loads((w / "drc.json").read_text())["violations"])
        res["drc"], res["shorts"], res["drc_types"] = sum(c.values()), c.get("shorting_items", 0), dict(c)
    except Exception as e:
        res["drc_error"] = repr(e)[:120]
    try:
        import e205_dirs as E
        res["vias"] = E.shares(autopsy_mod(), routed)[1]
    except Exception as e:
        res["vias_error"] = repr(e)[:120]
    return res


def main():
    if "--dirs-only" in sys.argv:
        print(json.dumps(dirs()))
        return
    arms, n = arg("--arms", "D,H,Q").split(","), int(arg("--runs", "3"))
    budget = float(arg("--budget", "1914"))
    jobs = [(a, k, budget, f"{2 * i}-{2 * i + 1}") for i, (a, k) in enumerate((a, k) for a in arms for k in range(n))]
    OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(len(jobs)) as ex:
        runs = list(ex.map(one, jobs))
    (OUT / "table.json").write_text(json.dumps(runs, indent=1))
    for r in runs:
        print(json.dumps({k: r.get(k) for k in ("arm", "seed", "opens", "causes", "vias", "shorts", "drc")}))


main()
