"""E168: raw-SES arm A rerun + raised-clearance arms B (all 300um) and C (smd_smd 203.2um), both boards.
usage: e168_run.py   -> runs/builder/e168/<board>-<arm>/res.json, runs.json"""
import json, re, shutil, subprocess, sys, time
from multiprocessing import Pool
from pathlib import Path
sys.path.insert(0, ".")
from eval import kicad_py, drc, metrics
from eval.baselines import freerouting as base
from router.fr_keepout import keepout
R = Path("runs")
SRC = {"ExG": (R/"e143/e161/pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield", 753),
       "P8000": (R/"e143/e161/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator", 713)}
OUT = (R/"builder/e168").resolve()


def arm_run(a):
    board, arm = a
    src, jt = SRC[board]
    out = OUT/f"{board}-{arm}"; out.mkdir(parents=True, exist_ok=True)
    w = out/"work"; w.mkdir(exist_ok=True)
    shutil.copy(src/"fr-work/board.kicad_pcb", w/"board.kicad_pcb")
    dsn = (src/"fr-work/board.dsn").read_text()
    if arm == "B":
        dsn = re.sub(r"\(clearance ([\d.]+)\)", "(clearance 300)", dsn)
    elif arm == "C":
        dsn = re.sub(r"\(clearance [\d.]+ \(type smd_smd\)", "(clearance 203.2 (type smd_smd)", dsn)
    (w/"board.dsn").write_text(dsn)
    for f in src.glob("input.*"):
        shutil.copy(f, out/f.name)
    inp = out/"input.kicad_pcb"
    ses = w/"board.ses"
    cmd = [str(base.FREEROUTING), "-de", str(w/"board.dsn"), "-do", str(ses), "-mt", str(base.THREADS),
           f"--router.job_timeout={base._hms(jt)}", "--router.fanout.enabled=false"]
    t = time.time()
    with open(w/"freerouting.log", "w") as lg:
        subprocess.run(cmd, stdout=lg, stderr=subprocess.STDOUT, timeout=jt + 300, cwd=w)
    fr_s = round(time.time() - t)
    shutil.copy(ses, w/"raw.ses")
    txt, n = keepout.clamp_ses(ses.read_text(), 0.0)
    txt, n2 = keepout.widen_ses_to_class(txt, dsn)
    ses.write_text(txt)
    rt = out/"routed.kicad_pcb"
    kicad_py.run("import-ses", w/"board.kicad_pcb", ses, rt)
    for ext in (".kicad_pro", ".kicad_dru"):
        if (out/("input"+ext)).exists():
            shutil.copy(out/("input"+ext), out/("routed"+ext))
    r = drc.run(rt, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
    viol = r["report"]["violations"]
    cl = [v for v in viol if v["type"] == "clearance" and v["severity"] == "error"]
    kind = {"track_track": 0, "track_pad": 0, "other": 0}
    for v in cl:
        d = [i["description"].split()[0] for i in v["items"]]
        kind["track_track" if d == ["Track", "Track"] else "track_pad" if sorted(d) == ["Pad", "Track"] else "other"] += 1
    res = {"board": board, "arm": arm, "fr_s": fr_s, "errors": r["errors"], "shorts": r["shorts"],
           "opens": r["unconnected"], "clearance_errors": len(cl), "kinds": kind, "widened": n2}
    (out/"res.json").write_text(json.dumps(res))
    (out/"drc_clear.json").write_text(json.dumps(cl))
    return res


if __name__ == "__main__":
    jobs = [(b, a) for b in SRC for a in "ABC"]
    with Pool(6) as p:
        res = p.map(arm_run, jobs)
    (OUT/"runs.json").write_text(json.dumps(res))
    print(json.dumps(res)[:1500])
