"""E102: fr-keepout-v50 (arm on: --time-shares --progress-window) against plain v40 (arm off), at the board's e13 budget
(3 s per required connection, min 600, max 7200). Both arms of all boards run as parallel processes.
usage: e102_launch.py dry|run [--boards a,b] [--budget N] [--out DIR]
dry = clock_cb2, budget 600 forced, outputs in runs/builder/e102/dry/. run = Aleste + karabas-nano revB, e13 budgets.
Writes <out>/summary.json: per arm and board opens, per-stage opens/free/seconds, end reason, shorts, clearance."""
import importlib.util
import json
import os
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = Path.home() / "pcb-data" / "pcbench"
BOARDS = {"Aleste": "Aleste-520EX_aleste", "karabas": "karabas-nano_karabas-nano-revB", "clock_cb2": "clock_cb2"}
CMD = json.loads((ROOT / "router/candidates/fr-keepout.json").read_text())["command"]
SHARES = "--time-shares"
WALL_EXTRA_S = 900


def autopsy_mod():
    spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def e13_budget(ap, inp):
    n = len(ap.ratsnest(ap.parse_board(Path(inp)), max_pads=5000))
    return n, int(min(7200, max(600, 3 * n)))


def command(arm, inp, out, budget):
    c = [x for x in CMD]
    c = [str(budget) if x == "{budget_s}" else "0" if x == "{seed}" else inp if x == "{input}" else out if x == "{output}" else x
         for x in c]
    if arm == "off":
        c = [x for x in c if x != SHARES]
    else:
        c.append("--progress-window")
    return c


def drc(pcb, out):
    try:
        subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "--output", str(out),
                        str(pcb)], capture_output=True, text=True, timeout=900)
        d = json.loads(Path(out).read_text())
        c = Counter(v["type"] for v in d["violations"])
        return {"shorts": c.get("shorting_items", 0), "clearance": c.get("clearance", 0), "drc_unconnected": len(d.get("unconnected_items", []))}
    except Exception as e:  # noqa: BLE001
        return {"drc_error": str(e)[:100]}


def measure(ap, arm, board, d, inp, budget, secs, rc, killed):
    out = d / "out.kicad_pcb"
    res = {"arm": arm, "board": board, "budget_s": budget, "seconds": secs, "rc": rc, "killed": killed}
    if not out.exists():
        res["end"] = "killed (wall)" if killed else "no output"
        return res
    a = ap.autopsy(out, inp, None, None, crossings_budget=0)
    res.update(opens=a["opens"], classes=a["classes"], connections=a["connections"], vias=a["vias"]["ours"])
    res.update(drc(out, d / "drc.json"))
    stages, prev = [], 0.0
    sd = d / "stages"
    trace = {}
    if (sd / "trace.jsonl").exists():
        for line in (sd / "trace.jsonl").read_text(errors="replace").splitlines():
            try:
                r = json.loads(line)
                trace[r["file"]] = r
            except (ValueError, KeyError):
                pass
    for p in sorted(sd.glob("*.kicad_pcb")) if sd.is_dir() else []:
        try:
            s = ap.autopsy(p, inp, None, None, crossings_budget=0)
        except Exception as e:  # noqa: BLE001
            stages.append({"file": p.name, "error": str(e)[:100]})
            continue
        t = (trace.get(p.name) or {}).get("t_s")
        stages.append({"stage": (trace.get(p.name) or {}).get("stage", p.stem), "opens": s["opens"], "free": s["classes"]["free"],
                       "t_s": t, "stage_s": round(t - prev, 1) if t is not None else None})
        prev = t if t is not None else prev
    res["stages"] = stages
    imp = next((s for s in stages if s.get("stage") == "import"), None)
    if imp:
        res["opens_after_import"] = imp["opens"]
        res["connected_after_import"] = imp["opens"] - a["opens"]
    res["end"] = "done" if a["opens"] == 0 else "budget" if secs >= 0.9 * budget else "no progress"
    return res


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "dry"
    opt = {sys.argv[i]: sys.argv[i + 1] for i in range(2, len(sys.argv) - 1, 2)}
    names = opt.get("--boards", "clock_cb2" if mode == "dry" else "Aleste,karabas").split(",")
    outroot = ROOT / opt.get("--out", "runs/builder/e102/dry" if mode == "dry" else "runs/builder/e102")
    ap = autopsy_mod()
    jobs = []
    env = dict(os.environ, PCB_STAGES="1")
    env.pop("DISPLAY", None)
    for name in names:
        inp = str(DATA / BOARDS[name] / "unrouted.kicad_pcb") if name != "clock_cb2" else None
        if name == "clock_cb2":
            cand = DATA / "clock_cb2"
            inp = str(next(iter(sorted(cand.glob("unrouted.kicad_pcb"))), None) or next(iter(sorted(cand.glob("*.kicad_pcb")))))
        n, budget = e13_budget(ap, inp)
        if "--budget" in opt:
            budget = int(opt["--budget"])
        elif mode == "dry":
            budget = 600
        print(f"{name}: {n} connections, budget_s {budget}", flush=True)
        for arm in ("off", "on"):
            d = outroot / arm / name
            d.mkdir(parents=True, exist_ok=True)
            log = open(d / "run.log", "w")
            p = subprocess.Popen(command(arm, inp, str(d / "out.kicad_pcb"), budget), cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
            jobs.append(dict(arm=arm, board=name, d=d, inp=inp, budget=budget, p=p, t0=time.monotonic(), killed=False, secs=None))
    while any(j["secs"] is None for j in jobs):
        time.sleep(5)
        for j in jobs:
            if j["secs"] is not None:
                continue
            if j["p"].poll() is not None:
                j["secs"] = round(time.monotonic() - j["t0"])
            elif time.monotonic() - j["t0"] > j["budget"] + WALL_EXTRA_S:
                j["p"].kill()
                j["killed"] = True
                j["secs"] = round(time.monotonic() - j["t0"])
    rows = [measure(ap, j["arm"], j["board"], j["d"], j["inp"], j["budget"], j["secs"], j["p"].returncode, j["killed"]) for j in jobs]
    (outroot / "summary.json").write_text(json.dumps(rows, indent=1))
    for r in rows:
        print(r["arm"], r["board"], "opens", r.get("opens"), "free", (r.get("classes") or {}).get("free"), "s", r["seconds"],
              "end", r["end"], "shorts", r.get("shorts"), "clr", r.get("clearance"), "stages", len(r.get("stages", [])), "after_import", r.get("connected_after_import"))


if __name__ == "__main__":
    main()
