"""pcb-4wt8 step 1 (informational): local 180-degree move at the open ends of placement-v4's placements, route ON/OFF.

usage: python3 scripts/place_v12_step1.py prep            # per target: candidates, P0, moved.kicad_pcb
       python3 scripts/place_v12_step1.py route <batch>   # runs the routes of a batch (see JOBS), 275 s each
       python3 scripts/place_v12_step1.py table           # open ON vs OFF x2, errors, summary.json
Pinned to CPUs 0-7,16-23. Output runs/builder/joint-search-v4/<board>/{moved,on,off1,off2}.*"""
import json
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
RUN = ROOT / "runs/eval/placement-v4-place-v2-rs-e9-r1/place-v2-rs"
OUT = ROOT / "runs/builder/joint-search-v4"
DATA = ROOT / "data/boards/placement"
KPY = "/usr/bin/python3"
BUDGET = 275
T = ["ThinkerShield_ThinkerShield", "bee-light-measurement-matrix_bee-light-measurement-matrix",
     "fan_controller_fan_controller", "iCE40-IO_ICE40-IO_Rev_A", "LiPoSensor_lipo_sensor",
     "kitspace_Driverino-Shield", "NavigationThing_NavigationThing"]


def sib(p, ext):
    return Path(p).with_suffix(ext)


def cp(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    for ext in (".kicad_pro", ".kicad_dru"):
        if sib(src, ext).exists():
            shutil.copyfile(sib(src, ext), sib(dst, ext))


def p0(inp, placed, fixed):
    t = OUT / "_p0tmp"
    t.mkdir(exist_ok=True)
    shutil.copyfile(placed, t / "p.kicad_pcb")
    for ext in (".kicad_pro", ".kicad_dru"):
        sib(t / "p.kicad_pcb", ext).unlink(missing_ok=True)
        if sib(inp, ext).exists():
            shutil.copyfile(sib(inp, ext), sib(t / "p.kicad_pcb", ext))
    r = subprocess.run([sys.executable, "-m", "eval.placement", str(inp), str(t / "p.kicad_pcb"), str(fixed)], cwd=ROOT,
                       capture_output=True, text=True, timeout=180)
    return bool(json.loads(r.stdout.strip().splitlines()[-1]).get("P0_ok"))


def helper(*args):
    r = subprocess.run([KPY, str(ROOT / "router/place/local_move.py"), *map(str, args)], capture_output=True, text=True)
    return json.loads([ln for ln in r.stdout.splitlines() if ln.startswith("{")][-1])


def prep_one(bid):
    from eval import drc, metrics
    from router.fr_keepout import fallback
    d, w = RUN / bid, OUT / bid
    w.mkdir(parents=True, exist_ok=True)
    placed = d / "place/placed.kicad_pcb"
    if not placed.exists():
        placed = d / "placed.kicad_pcb"
    fixed, inp = DATA / bid / "fixed.json", DATA / bid / "input.kicad_pcb"
    rep = drc.run(d / "routed.kicad_pcb", rules_from=placed, severity_overrides=metrics.POLICY, return_report=True)
    conns = fallback.connections(rep["report"])
    cp(placed, w / "base.kicad_pcb")
    res = helper(d / "routed.kicad_pcb", w / "base.kicad_pcb", fixed, json.dumps(conns), w)
    acc = []
    for c in res["cands"]:
        if p0(inp, w / ("cand-" + c["ref"] + ".kicad_pcb"), fixed):
            acc.append(c["ref"])
    # greedy, cumulative P0
    keep = []
    for r in acc:
        helper(d / "routed.kicad_pcb", w / "base.kicad_pcb", fixed, "[]", w, json.dumps(keep + [r]))
        if p0(inp, w / "moved.kicad_pcb", fixed):
            keep.append(r)
    if keep:
        helper(d / "routed.kicad_pcb", w / "base.kicad_pcb", fixed, "[]", w, json.dumps(keep))
        for ext in (".kicad_pro", ".kicad_dru"):
            if sib(w / "base.kicad_pcb", ext).exists():
                shutil.copyfile(sib(w / "base.kicad_pcb", ext), sib(w / "moved.kicad_pcb", ext))
    row = {"board": bid, "open_designs": len(conns), "cands": res["cands"], "p0_ok_single": acc, "moved": keep,
           "p0_moved": bool(keep) and p0(inp, w / "moved.kicad_pcb", fixed)}
    (w / "prep.json").write_text(json.dumps(row, indent=1))
    return {k: row[k] for k in ("board", "moved", "p0_moved")} | {"open": len(conns), "cands": len(res["cands"])}


def route_job(job):
    bid, tag = job
    w = OUT / bid
    src = w / ("moved.kicad_pcb" if tag == "on" else "base.kicad_pcb")
    if not src.exists():
        return {"board": bid, "tag": tag, "skip": "no move"}
    dst = w / tag
    dst.mkdir(exist_ok=True)
    cp(src, dst / "in.kicad_pcb")
    out = dst / "out.kicad_pcb"
    out.unlink(missing_ok=True)
    with open(dst / "router.log", "w") as lg:
        st = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(dst / "in.kicad_pcb"), str(out),
                             str(BUDGET), "0"], cwd=ROOT, stdout=lg, stderr=lg, timeout=BUDGET + 120)
    row = {"board": bid, "tag": tag, "rc": st.returncode}
    try:
        from eval import drc, metrics
        from router.fr_keepout import fallback
        rep = drc.run(out, rules_from=dst / "in.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
        row["open"] = len(fallback.connections(rep["report"]))
        t = metrics.tiers(dst / "in.kicad_pcb", out, 0.0)
        row.update(T0=t["T0_integrity_ok"], T1=t["T1_shorts"], T2=t["T2_legal_completion"], T3=t["T3_drc_errors"])
    except Exception as e:  # noqa: BLE001
        row["error"] = str(e)[:150]
    (dst / "row.json").write_text(json.dumps(row))
    return row


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cmd = sys.argv[1]
    if cmd == "prep":
        for b in T:
            print(json.dumps(prep_one(b)), flush=True)
    elif cmd == "route":
        jobs = [(b, t) for t in sys.argv[2:] for b in T] if len(sys.argv) > 2 else []
        with ThreadPoolExecutor(8) as ex:
            for r in ex.map(route_job, jobs):
                print(json.dumps(r), flush=True)
    elif cmd == "table":
        tab = {}
        for b in T:
            tab[b] = {}
            for t in ("on", "off1", "off2"):
                f = OUT / b / t / "row.json"
                if f.exists():
                    tab[b][t] = json.loads(f.read_text())
            pf = OUT / b / "prep.json"
            tab[b]["moved"] = json.loads(pf.read_text())["moved"] if pf.exists() else None
        (OUT / "summary.json").write_text(json.dumps(tab, indent=1))
        for b, v in tab.items():
            g = lambda t, k: v.get(t, {}).get(k)  # noqa: E731
            print(b[:22], v["moved"], "open on/off1/off2", g("on", "open"), g("off1", "open"), g("off2", "open"),
                  "err", g("on", "T3"), g("off1", "T3"), g("off2", "T3"))


main()
