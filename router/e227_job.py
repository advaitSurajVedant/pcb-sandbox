"""E227 hand-off ceiling job: the designer's copper of the 8.5 bundle nets copied onto the stripped input (arm FIX: locked,
arm FREE: unlocked), then Router v40 (router.fr_keepout, e14 time plan, PCB_STAGES=1, PCB_E190=1) routes the rest.
usage: e227_job.py [--boards tiny,k,p] [--arms FIX,FREE] [--jobs 4] [--out runs/builder/e227]
Launch (dense boards): tools/gpu-run e227 uv run python router/e227_job.py --jobs 4
Per run: <out>/<board>_<arm>/{input,routed}.kicad_pcb, drc.json, autopsy.json, bundles.json, run.json; table.md."""
import json
import os
import shutil
import subprocess
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
NAMES = {"tiny": "tiny-8088_Computer", "k": "karabas-nano_karabas-nano-revB",
         "p": "P8000_WDC_Emulator_P8000_WDC_Emulator",
         "a": "Aleste-520EX_aleste"}
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
V40_E216 = {"k": 22, "p": 18}


def sh(cmd, **kw):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, **kw)


def one(w, arm, out):
    name = NAMES[w]
    bid = "pcbench__" + name
    inp = ROOT / f"runs/structure-freeze/dev-v2-rs2/{bid}/input.kicad_pcb"
    des = ROOT / f"runs/fixtures/{name}/raw.kicad_pcb"
    d = out / f"{w}_{arm}"
    d.mkdir(parents=True, exist_ok=True)
    res = dict(board=name, arm=arm)
    r = sh(["/usr/bin/python3", "router/e227_handoff.py", str(inp), str(des), str(d / "input.kicad_pcb"), arm.lower(),
            str(d / "copy.json")])
    if r.returncode:
        res["error"] = "copy: " + r.stderr[-300:]
        return res
    res["copy"] = json.loads(r.stdout.strip().splitlines()[-1])
    from eval import budget
    bud = min(14400.0, max(600.0, 6.0 * budget.for_board("dev-v2-rs2", bid)["required"]))
    env = dict(os.environ, PCB_STAGES="1", PCB_WITH_RULES="1", PCB_E190="1", E161_OUT="e227")
    t1 = time.time()
    with open(d / "log.json", "w") as lo, open(d / "err.log", "w") as er:
        p = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(d / "input.kicad_pcb"),
                            str(d / "routed.kicad_pcb"), str(int(bud)), "0"] + FLAGS, cwd=ROOT, env=env, stdout=lo, stderr=er)
    res.update(budget_s=int(bud), route_s=round(time.time() - t1, 1), exit=p.returncode)
    if not (d / "routed.kicad_pcb").exists():
        return res
    plain = d / "plain_input.kicad_pcb"
    shutil.copyfile(inp, plain)
    for ext in (".kicad_pro", ".kicad_dru"):
        s = inp.with_suffix(ext)
        if s.exists():
            shutil.copyfile(s, plain.with_suffix(ext))
    sh([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "--output",
        str(d / "drc.json"), str(d / "routed.kicad_pcb")], timeout=900)
    sh(["python3", "tools/autopsy.py", "board", str(d / "routed.kicad_pcb"), "--input", str(plain), "--designer", str(des),
        "--json", str(d / "autopsy.json")], timeout=900)
    sh(["python3", "tools/autopsy.py", "bundles", str(plain), "--routed", str(d / "routed.kicad_pcb"), "--designer", str(des),
        "--json", str(d / "bundles.json")], timeout=900)
    # FIX copper unchanged after routing: every copied track must still be in the routed board, locked
    res.update(summarize(d, w))
    (d / "run.json").write_text(json.dumps(res, indent=1))
    return res


def summarize(d, w):
    s = {}
    try:
        a = json.load(open(d / "autopsy.json"))
        s["opens"] = a["opens"]
        s["causes"] = a["classes"]
        bn = set(json.load(open(d / "copy.json"))["per_net"])
        kinds = Counter()
        for o in a["list"]:
            if o["class"] == "wires":
                for bl in o["blockers"]:
                    nm = bl if isinstance(bl, str) else (bl.get("net") if isinstance(bl, dict) else str(bl))
                    kinds["bundle" if nm in bn else "single"] += 1
        s["wire_blockers"] = dict(kinds)
    except Exception as e:
        s["autopsy_err"] = str(e)[:80]
    try:
        j = json.load(open(d / "drc.json"))
        s["drc"] = dict(Counter(v["type"] for v in j["violations"]))
    except Exception as e:
        s["drc_err"] = str(e)[:80]
    try:
        b = json.load(open(d / "bundles.json"))
        s["bundle_score"] = b.get("score", b.get("bundle_score"))
        s["bundle_keys"] = [k for k in b if k != "list"][:8]
    except Exception as e:
        s["bundles_err"] = str(e)[:80]
    r = sh(["/usr/bin/python3", "router/e227_handoff.py", "--verify", str(d / "input.kicad_pcb"), str(d / "routed.kicad_pcb")])
    s["copper_check"] = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-120:]
    return s


def main():
    a = sys.argv[1:]
    boards = a[a.index("--boards") + 1].split(",") if "--boards" in a else ["k", "p"]
    arms = a[a.index("--arms") + 1].split(",") if "--arms" in a else ["FIX", "FREE"]
    jobs = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4
    out = Path(a[a.index("--out") + 1]) if "--out" in a else ROOT / "runs/builder/e227"
    todo = [(w, arm) for w in boards for arm in arms]
    allres = []
    with ThreadPoolExecutor(jobs) as ex:
        for r in ex.map(lambda t: one(*t, out), todo):
            allres.append(r)
            print(json.dumps(r), flush=True)
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps(allres, indent=1))
    rows = ["| board | arm | opens | DRC | bundle score | route s |", "|---|---|---|---|---|---|"]
    for r in allres:
        rows.append(f"| {r['board']} | {r['arm']} | {r.get('opens')} | {r.get('drc')} | {r.get('bundle_score')} | {r.get('route_s')} |")
    (out / "table.md").write_text("\n".join(rows) + "\n")


if __name__ == "__main__":
    main()
