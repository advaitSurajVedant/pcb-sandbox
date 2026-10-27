"""E157 step 1: planner-only runs (e136 plan, no Freerouting) with a bundle-order seed.
usage: e157_run.py <board name> <seed comma list|-> <parallel> [timeout_s]   (seed 0 = current order)
Out: runs/builder/e157/<board>/s<seed>/plan.kicad_pcb + res.json. Prints one JSON line per run."""
import json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))


def run(job):
    name, seed, to = job
    w = root / "runs/builder/e157" / name / ("s%s" % seed)
    w.mkdir(parents=True, exist_ok=True)
    src = Path.home() / "pcb-data/pcbench" / name
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        if (src / ("unrouted" + ext)).exists():
            shutil.copyfile(src / ("unrouted" + ext), w / ("input" + ext))
    req = root / "eval/suites/rs/dev-v2-rs/pcbench__" / "x"
    req = root / "eval/suites/rs/dev-v2-rs" / ("pcbench__" + name) / "input.required.json"
    env = dict(os.environ)
    if seed:
        env["E157_SEED"] = str(seed)
    t = time.monotonic()
    try:
        r = subprocess.run(["/usr/bin/python3", "-m", "router.fr_keepout.e136", str(w / "input.kicad_pcb"), str(w / "plan.kicad_pcb"),
                            str(req) if req.exists() else "-", "900"], cwd=root, env=env, capture_output=True, text=True, timeout=to)
        st = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception as e:  # noqa: BLE001
        st = {"error": str(e)[:200]}
    st["wall_s"] = round(time.monotonic() - t, 1)
    st.update(board=name, seed=seed)
    json.dump(st, open(w / "res.json", "w"))
    return st


if __name__ == "__main__":
    names = sys.argv[1].split(",")
    seeds = [int(x) for x in sys.argv[2].split(",")]
    par = int(sys.argv[3])
    to = float(sys.argv[4]) if len(sys.argv) > 4 else 300
    with ThreadPoolExecutor(par) as ex:
        for st in ex.map(run, [(n, s, to) for s in seeds for n in names]):
            print(json.dumps({k: st.get(k) for k in ("board", "seed", "wall_s", "connections", "left", "vias", "bundles2", "error")}), flush=True)
