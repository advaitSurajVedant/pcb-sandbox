"""E229 one-bundle swap job on P8000: routes S1..S13 (built by router/e229_swap.py build) with Router v40's stages (router.fr_keepout,
e14 time plan, PCB_STAGES=1, PCB_E190=1), then autopsy + DRC + copper check per swap; writes <out>/swap.md and summary.json.
usage: e229_job.py [--only 1,2] [--jobs 4] [--out runs/builder/e229]
Launch: tools/gpu-run e229 uv run python router/e229_job.py --jobs 4   (builds the inputs first when S<n>/input.kicad_pcb is missing)
Reuses router/e227_job.py (summarize, FLAGS); does not change it."""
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
sys.path.insert(0, str(ROOT / "router"))
import e227_job as E  # noqa: E402

NAME = E.NAMES["p"]
BID = "pcbench__" + NAME


def one(n, out):
    inp = ROOT / f"runs/structure-freeze/dev-v2-rs2/{BID}/input.kicad_pcb"
    des = ROOT / f"runs/fixtures/{NAME}/raw.kicad_pcb"
    d = out / (f"S{n}" if isinstance(n, int) else n)
    res = dict(swap=n)
    if not isinstance(n, int):
        base = out / n[0]  # H1, H2 are run copies of the split input H (Z1, Z2 of Z)
        if not (base / "input.kicad_pcb").exists():
            r = E.sh(["/usr/bin/python3", "router/e229_swap.py", "split", "--which", n[0], "--out", str(out)])
        shutil.copytree(base, d, dirs_exist_ok=True)
    elif not (d / "input.kicad_pcb").exists():
        r = E.sh(["/usr/bin/python3", "router/e229_swap.py", "build", "--only", str(n), "--out", str(out)])
        if r.returncode:
            res["error"] = "build: " + r.stderr[-300:]
            return res
    cj = json.load(open(d / "copy.json"))
    res["copy"] = {k: v for k, v in cj.items() if k not in ("per_net", "swap_nets")}
    from eval import budget
    bud = min(14400.0, max(600.0, 6.0 * budget.for_board("dev-v2-rs2", BID)["required"]))
    env = dict(os.environ, PCB_STAGES="1", PCB_WITH_RULES="1", PCB_E190="1", E161_OUT="e229")
    t1 = time.time()
    with open(d / "log.json", "w") as lo, open(d / "err.log", "w") as er:
        p = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(d / "input.kicad_pcb"),
                            str(d / "routed.kicad_pcb"), str(int(bud)), "0"] + E.FLAGS, cwd=ROOT, env=env, stdout=lo, stderr=er)
    res.update(budget_s=int(bud), route_s=round(time.time() - t1, 1), exit=p.returncode)
    if not (d / "routed.kicad_pcb").exists():
        return res
    plain = d / "plain_input.kicad_pcb"
    shutil.copyfile(inp, plain)
    for ext in (".kicad_pro", ".kicad_dru"):
        s = inp.with_suffix(ext)
        if s.exists():
            shutil.copyfile(s, plain.with_suffix(ext))
    E.sh([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "--output",
          str(d / "drc.json"), str(d / "routed.kicad_pcb")], timeout=900)
    E.sh(["python3", "tools/autopsy.py", "board", str(d / "routed.kicad_pcb"), "--input", str(plain), "--designer", str(des),
          "--json", str(d / "autopsy.json")], timeout=900)
    E.sh(["python3", "tools/autopsy.py", "bundles", str(plain), "--routed", str(d / "routed.kicad_pcb"), "--designer", str(des),
          "--json", str(d / "bundles.json")], timeout=900)
    res.update(E.summarize(d, "p"))
    (d / "run.json").write_text(json.dumps(res, indent=1))
    return res


def main():
    a = sys.argv[1:]
    only = [x if x[0] in "HZ" else int(x) for x in a[a.index("--only") + 1].split(",")] if "--only" in a else list(range(1, 14))
    jobs = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4
    out = Path(a[a.index("--out") + 1]) if "--out" in a else ROOT / "runs/builder/e229"
    out.mkdir(parents=True, exist_ok=True)
    allres = []
    with ThreadPoolExecutor(jobs) as ex:
        for r in ex.map(lambda n: one(n, out), only):
            allres.append(r)
            print(json.dumps(r), flush=True)
    (out / "summary.json").write_text(json.dumps(allres, indent=1))
    rows = ["| swap | opens (v40 18, designer-all 8, ours-all 32-34) | causes | wire blockers bundle/single | DRC | copper kept | route s |",
            "|---|---|---|---|---|---|---|"]
    for r in allres:
        rows.append(f"| {'S' if isinstance(r['swap'], int) else ''}{r['swap']} | {r.get('opens')} | {r.get('causes')} | {r.get('wire_blockers')} | {r.get('drc')} | "
                    f"{r.get('copper_check')} | {r.get('route_s')} |")
    (out / "swap.md").write_text("\n".join(rows) + "\n")


if __name__ == "__main__":
    main()
