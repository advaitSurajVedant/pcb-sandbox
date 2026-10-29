"""E210 fast loop: one router version on the target boards plus 5 clean ones, all at once, one table.

usage: uv run python scripts/fastloop.py run <tag> [--boards a,b,..] [--module router.fr_keepout] [--env K=V ...]
                                          [--scale 1.0] [--budget-s N] [--parallel N] [--e14] [--no-cache]
       uv run python scripts/fastloop.py table <tag>        (reprint the table of a finished/partial run)
Long runs: tools/gpu-run fastloop uv run python router/fastloop_run.py run <tag> ...   (poll with --status; never wait).

Per board: copies the pcbench input (+ .kicad_pro/.kicad_dru), runs `python -m <module> in out budget 0 <v40 flags>`
with PCB_STAGES=1 into runs/builder/fastloop/<tag>/<board>/, then autopsy board + bundles. Default budget = the e13
time plan (3 s/connection, 600..7200) x --scale; --e14 uses the e14 plan (6 s/connection).
Cache (builder runs only, runs/builder/fastloop/cache/): a router run is reused when the sha of (input board, module,
flags, env, budget, router/ source tree) equals a saved one -- the whole run is the unit (the router has no
stage-resume hook, so a stage is only reusable when everything upstream and the code are unchanged); the autopsy and
bundle numbers are cached by the routed board's sha. Parallel: min(boards, cores//3, free GB//4): Freerouting is
multi-threaded, so about 3 cores per board keeps times near a solo run.
Numbers are informational (not the Referee's).
"""
import argparse, hashlib, json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "runs/builder/fastloop"
CACHE = OUT / "cache"
DATA = Path.home() / "pcb-data/pcbench"
TARGETS = ["karabas-nano_karabas-nano-revB", "Aleste-520EX_aleste", "P8000_WDC_Emulator_P8000_WDC_Emulator",
           "OpenHardwareExG_Shield_OpenHardwareExG_Shield"]
CLEAN = ["mechkeys_isp", "mini-whip_mini-whip", "deskbot_breakout", "NiMH-Charger_NiMH_Charger",
         "SynthDrumTrigger_Synth_Drum_Trigger"]
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]  # v40's


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def tree_sha():
    h = hashlib.sha256()
    for p in sorted((ROOT / "router").rglob("*.py")):
        if "__pycache__" in p.parts or p.name.endswith("_launch.py") or p.name.startswith("fastloop"):
            continue
        h.update(str(p.relative_to(ROOT)).encode())
        h.update(p.read_bytes())
    return h.hexdigest()


def budget_for(name, a):
    if a.budget_s:
        return a.budget_s
    bid = "pcbench__" + name
    try:
        if a.e14:
            r = json.load(open(ROOT / "eval/budget_records/dev-v2-rs2-e14.json"))["boards"][bid]["route_s"]
        else:
            from eval import budget
            r = budget.for_board("dev-v2-rs2", bid)["route_s"]
    except Exception:
        r = 600.0
    return max(30.0, r * a.scale)


def env_of(a):
    e = dict(os.environ, PCB_STAGES="1")
    for kv in a.env:
        k, v = kv.split("=", 1)
        e[k] = v
    return e


def analyse(name, routed, inp, w):
    """autopsy board + bundles, cached by the routed board's and the input's sha."""
    key = sha_file(routed) + "-" + sha_file(inp)
    cf = CACHE / "an" / (key + ".json")
    if cf.exists():
        return json.load(open(cf))
    res = {}
    des = ROOT / "runs/fixtures" / name / "raw.kicad_pcb"
    jb, jc = w / "autopsy.json", w / "bundles.json"
    subprocess.run(["python3", "tools/autopsy.py", "board", str(routed), "--input", str(inp), "--json", str(jb)],
                   cwd=ROOT, capture_output=True, timeout=1800)
    if des.exists():
        subprocess.run(["python3", "tools/autopsy.py", "bundles", str(inp), "--routed", str(routed), "--designer",
                        str(des), "--json", str(jc)], cwd=ROOT, capture_output=True, timeout=1800)
    try:
        j = json.load(open(jb))
        res.update(opens=j["opens"], connections=j["connections"], classes=j["classes"], vias=j["vias"].get("ours"),
                   live=j.get("live", {}).get("score"))
    except Exception as e:
        res["autopsy_error"] = str(e)[:80]
    try:
        j = json.load(open(jc))
        res.update(bscore=j["score"], bundles=j["bundles"], bwires=j["wires"], kept=j["kept_mm"])
    except Exception:
        pass
    cf.parent.mkdir(parents=True, exist_ok=True)
    json.dump(res, open(cf, "w"))
    return res


def run_board(job):
    name, a, tag, tsha = job
    w = OUT / tag / name
    w.mkdir(parents=True, exist_ok=True)
    src = DATA / name
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        if (src / ("unrouted" + ext)).exists():
            shutil.copyfile(src / ("unrouted" + ext), w / ("input" + ext))
    b = budget_for(name, a)
    env = env_of(a)
    sett = {"module": a.module, "flags": FLAGS, "budget": int(b),
            "env": {k: v for k, v in sorted(env.items()) if k.startswith("PCB_")}, "tree": tsha}
    key = hashlib.sha256((sha_file(w / "input.kicad_pcb") + json.dumps(sett, sort_keys=True)).encode()).hexdigest()[:20]
    cd = CACHE / "run" / key
    t0 = time.time()
    hit = False
    if cd.exists() and not a.no_cache and (cd / "routed.kicad_pcb").exists():
        shutil.copyfile(cd / "routed.kicad_pcb", w / "routed.kicad_pcb")
        if (cd / "stages").exists():
            shutil.rmtree(w / "stages", ignore_errors=True)
            shutil.copytree(cd / "stages", w / "stages")
        secs = json.load(open(cd / "meta.json"))["secs"]
        hit, rc = True, 0
    else:
        with open(w / "log.json", "w") as lo, open(w / "err.log", "w") as er:
            r = subprocess.run(["uv", "run", "python", "-m", a.module, str(w / "input.kicad_pcb"),
                                str(w / "routed.kicad_pcb"), str(int(b)), "0"] + FLAGS, cwd=ROOT, env=env, stdout=lo,
                               stderr=er)
        rc, secs = r.returncode, round(time.time() - t0, 1)
        if rc == 0 and (w / "routed.kicad_pcb").exists():
            cd.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(w / "routed.kicad_pcb", cd / "routed.kicad_pcb")
            if (w / "stages").exists():
                shutil.rmtree(cd / "stages", ignore_errors=True)
                shutil.copytree(w / "stages", cd / "stages")
            json.dump({"secs": secs, "settings": sett}, open(cd / "meta.json", "w"))
    row = {"board": name, "budget": int(b), "secs": secs, "cached": hit, "rc": rc}
    if (w / "routed.kicad_pcb").exists():
        row.update(analyse(name, w / "routed.kicad_pcb", w / "input.kicad_pcb", w))
    json.dump(row, open(w / "row.json", "w"))
    return row


def table(tag):
    rows = [json.load(open(p)) for p in sorted((OUT / tag).glob("*/row.json"))]
    L = ["%-34s %6s %6s %5s %-17s %6s %5s %3s" % ("board", "budget", "secs", "opens", "free/via/wires/wall", "bundle",
                                                  "vias", "rc")]
    for r in sorted(rows, key=lambda r: r["board"]):
        c = r.get("classes") or {}
        cs = "/".join(str(c.get(k, "-")) for k in ("free", "via", "wires", "walled"))
        bs = "%.2f" % r["bscore"] if r.get("bscore") is not None else "-"
        L.append("%-34s %6s %6s %5s %-17s %6s %5s %3s%s" % (r["board"][:34], r["budget"], r["secs"], r.get("opens", "-"),
                                                          cs, bs, r.get("vias", "-"), r["rc"],
                                                          " (cached)" if r.get("cached") else ""))
    if rows:
        L.append("slowest %.0f s, sum %.0f s (informational)" % (max(r["secs"] for r in rows),
                                                                 sum(r["secs"] for r in rows)))
    s = "\n".join(L)
    (OUT / tag).mkdir(parents=True, exist_ok=True)
    (OUT / tag / "table.txt").write_text(s + "\n")
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "table"])
    ap.add_argument("tag")
    ap.add_argument("--boards", default="")
    ap.add_argument("--module", default="router.fr_keepout")
    ap.add_argument("--env", action="append", default=[])
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--budget-s", type=float, default=0)
    ap.add_argument("--parallel", "--jobs", dest="parallel", type=int, default=0)
    ap.add_argument("--e14", action="store_true")
    ap.add_argument("--no-cache", action="store_true")
    a = ap.parse_args()
    if a.cmd == "table":
        print(table(a.tag))
        return
    boards = a.boards.split(",") if a.boards else TARGETS + CLEAN
    try:
        gb = int(subprocess.run(["free", "-g"], capture_output=True, text=True).stdout.split("\n")[1].split()[6])
    except Exception:
        gb = 16
    par = a.parallel or max(1, min(len(boards), (os.cpu_count() or 4) // 3, gb // 4))
    tsha = tree_sha()
    jobs = [(n, a, a.tag, tsha) for n in boards]
    jobs.sort(key=lambda j: -budget_for(j[0], a))  # longest first
    (OUT / a.tag).mkdir(parents=True, exist_ok=True)
    print("fastloop %s: %d boards, parallel %d" % (a.tag, len(boards), par), flush=True)
    with ThreadPoolExecutor(par) as ex:
        for r in ex.map(run_board, jobs):
            print("done", r["board"], r["secs"], "s opens", r.get("opens"), flush=True)
    print(table(a.tag))


if __name__ == "__main__":
    main()
