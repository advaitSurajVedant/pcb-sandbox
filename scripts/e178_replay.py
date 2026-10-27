"""E178: run Freerouting once per board, read the raw session back with none/legacy(v40)/fixed(v41) import,
count open connections (DRC unconnected) before and after legalize. usage: e178_replay.py -> runs/builder/e178/diag.json"""
import json, shutil, subprocess, sys, time
from multiprocessing import Pool
from pathlib import Path
sys.path.insert(0, ".")
from eval import kicad_py, drc, metrics
from eval.baselines import freerouting as base
from router.fr_keepout import keepout, legalize
SRC = Path("runs/eval/fr-keepout-v41-e13-c1/dev-v2-rs2")
BOARDS = ["pcbench__beast-phat_beast-phat", "pcbench__deskbot_breakout", "pcbench__kitspace_flypi"]
OUT = Path("runs/builder/e178").resolve()


def opens(rt, inp):
    r = drc.run(rt, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
    un = r["report"].get("unconnected_items", [])
    items = [[i.get("description", "")[:70] for i in u.get("items", [])] for u in un]
    return {"errors": r["errors"], "shorts": r["shorts"], "opens": r["unconnected"], "items": items}


def job(b):
    s = SRC / b / "s0"
    out = OUT / b
    w = out / "work"
    w.mkdir(parents=True, exist_ok=True)
    for f in ("board.dsn", "board.kicad_pcb"):
        shutil.copy(s / "fr-work" / f, w / f)
    for e in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        if (s / ("input" + e)).exists():
            shutil.copy(s / ("input" + e), out / ("input" + e))
    inp = out / "input.kicad_pcb"
    dsn = (w / "board.dsn").read_text()
    ses = w / "board.ses"
    if not (w / "raw.ses").exists():
        cmd = [str(base.FREEROUTING), "-de", str(w / "board.dsn"), "-do", str(ses), "-mt", str(base.THREADS),
               f"--router.job_timeout={base._hms(300)}", "--router.fanout.enabled=false"]
        with open(w / "freerouting.log", "w") as lg:
            subprocess.run(cmd, stdout=lg, stderr=subprocess.STDOUT, timeout=700, cwd=w)
        shutil.copy(ses, w / "raw.ses")
    res = {"board": b}
    for mode in ("none", "legacy", "fixed"):
        txt, _ = keepout.clamp_ses((w / "raw.ses").read_text(), 0.0)
        n = 0
        if mode != "none":
            txt, n = keepout.widen_ses_to_class(txt, dsn, legacy=(mode == "legacy"))
        sf = out / (mode + ".ses")
        sf.write_text(txt)
        rt = out / (mode + ".kicad_pcb")
        kicad_py.run("import-ses", w / "board.kicad_pcb", sf, rt)
        for e in (".kicad_pro", ".kicad_dru"):
            if (out / ("input" + e)).exists():
                shutil.copy(out / ("input" + e), out / (mode + e))
        r = {"widened": n, "import": opens(rt, inp)}
        lg = legalize.legalize(rt, inp)
        r["legalize_deleted"] = lg["deleted"]
        r["legal"] = opens(rt, inp)
        res[mode] = r
    (out / "res.json").write_text(json.dumps(res, indent=1))
    return {k: (v if k == "board" else [v["import"]["opens"], v["legal"]["opens"], v["legalize_deleted"], v["widened"]]) for k, v in res.items()}


if __name__ == "__main__":
    with Pool(3) as p:
        res = p.map(job, BOARDS)
    (OUT / "diag.json").write_text(json.dumps(res, indent=1))
    for r in res:
        print(r)
