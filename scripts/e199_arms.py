"""E199: perfect-label test. Per board, 3 arms of the via-free plan route (PCB_WITH_RULES=1 PCB_E181_PLAN_ONLY=1): control (no list),
oracle (E199_LIST = connections with cause via in >=2 of the 3 v40 e13 autopsies), random (same size, fixed seed).
Run: uv run python scripts/e199_arms.py <short: PSLab|120ch|Aleste|all> [budget_s] [arms comma list]
Out: runs/builder/e199/arms.json (merged per board/arm), work in runs/builder/e199/work/<short>/<arm>/. Informational."""
import json
import os
import random
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
BOARDS = {"PSLab": "pcbench__kitspace_PSLab", "120ch": "pcbench__kitspace_120-channel-test-board", "Aleste": "pcbench__Aleste-520EX_aleste"}
OUT = ROOT / "runs/builder/e199"


def ap_path(r, name):
    return ROOT / f"runs/autopsy/fr-keepout@v40-e13-{r}/dev-v2-rs2/{name}.json"


def lists(name):
    ap = {r: json.load(open(ap_path(r, name))) for r in ("c1", "c2", "c3")}
    cnt, info = {}, {}
    for r, a in ap.items():
        for o in a["list"]:
            if o["class"] == "via":
                k = (o["net"], tuple(o["a"]), tuple(o["b"]))
                cnt[k] = cnt.get(k, 0) + 1
                info[k] = {"net": o["net"], "a": o["a"], "b": o["b"]}
    oracle = [info[k] for k, n in cnt.items() if n >= 2]
    return ap["c1"]["input"], oracle


def all_conns(inp):
    import importlib.util
    sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
    A = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(A)
    b = A.parse_board(Path(inp))
    return [{"net": b["nets"][s[4]], "a": list(s[:2]), "b": list(s[2:4])} for s in A.ratsnest(b, max_pads=5000)]


def run_arm(short, arm, inp, lst, budget):
    w = OUT / "work" / short / arm
    keep = (len(sys.argv) > 4 and sys.argv[4] == "rescore") and (w / "routed.kicad_pcb").exists()   # score a finished arm again, no routing
    if not keep:
        shutil.rmtree(w, ignore_errors=True)
    w.mkdir(parents=True, exist_ok=True)
    src = ROOT / inp
    for f in src.parent.glob("input.*"):
        if f.is_file():
            shutil.copyfile(f, w / f.name)
    sd = ROOT / "runs/structure-freeze/dev-v2-rs2" / BOARDS[short]   # the designer list and rule files the run folder lacks
    for f in sd.glob("input.*"):
        if f.suffix != ".kicad_pcb" and not (w / f.name).exists():
            shutil.copyfile(f, w / f.name)
    env = dict(os.environ, PCB_WITH_RULES="1", PCB_E181_PLAN_ONLY="1")
    if lst is not None:
        (w / "list.json").write_text(json.dumps(lst))
        env["E199_LIST"] = str(w / "list.json")
    t0 = time.monotonic()
    if not keep:
      subprocess.run([sys.executable, "-m", "router.fr_keepout", str(w / "input.kicad_pcb"), str(w / "routed.kicad_pcb"), str(int(budget)), "0"],
                   cwd=ROOT, env=env, stdout=open(w / "log.json", "w"), stderr=open(w / "err.log", "w"), timeout=budget + 400)
    rec = {"rescored": keep, "runtime_s": round(time.monotonic() - t0), "list_size": None if lst is None else len(lst)}
    try:
        rec["e199"] = [ln for ln in open(w / "err.log") if "e199" in ln or "e136:" in ln][-1][:300]
    except Exception:  # noqa: BLE001
        pass
    from router.fr_keepout import e161
    rb = e161.rules_board(w / "input.kicad_pcb", w / "routed.kicad_pcb")
    rec["shorts"], rec["opens"], rec["errors"] = e161.scorer_key(w / "input.kicad_pcb", w / "routed.kicad_pcb", rb)
    j = w / "autopsy.json"
    subprocess.run(["uv", "run", "python", "tools/autopsy.py", "board", str(w / "routed.kicad_pcb"), "--input", str(w / "input.kicad_pcb"),
                    "--json", str(j)], cwd=ROOT, capture_output=True)
    try:
        a = json.load(open(j))
        cl = {}
        for o in a["list"]:
            cl[o["class"]] = cl.get(o["class"], 0) + 1
        rec["classes"] = cl
        rec["via_opens"] = cl.get("via", 0)
    except Exception as e:  # noqa: BLE001
        rec["autopsy_error"] = str(e)[:100]
    return rec


def main():
    which = sys.argv[1]
    budget = float(sys.argv[2]) if len(sys.argv) > 2 else None
    arms = (sys.argv[3] if len(sys.argv) > 3 else "control,oracle,random").split(",")
    res_p = OUT / "arms.json"
    res = json.load(open(res_p)) if res_p.exists() else {}
    jobs = []
    order = ["Aleste"] + [k for k in BOARDS if k != "Aleste"]
    for short in [k for k in order if which == "all" or k == which]:
        inp, oracle = lists(BOARDS[short])
        allc = all_conns(ROOT / inp)
        b = budget or 6.0 * len(allc)
        rnd = random.Random(199).sample(allc, min(len(oracle), len(allc)))
        res.setdefault(short, {"oracle_size": len(oracle), "budget_s": b})
        for arm in arms:
            jobs.append((short, arm, inp, {"control": None, "oracle": oracle, "random": rnd}[arm], b))
    import concurrent.futures as cf
    nproc = int(os.environ.get("E199_POOL", "4"))
    with cf.ProcessPoolExecutor(nproc) as ex:   # a pool of arms, Aleste's three first
        futs = {ex.submit(run_arm, *j): j for j in jobs}
        for f in cf.as_completed(futs):
            short, arm = futs[f][:2]
            try:
                res[short][arm] = f.result()
            except Exception as e:  # noqa: BLE001
                res[short][arm] = {"error": str(e)[:200]}
            res_p.write_text(json.dumps(res, indent=1))
            print(short, arm, json.dumps(res[short][arm])[:200], flush=True)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    main()
