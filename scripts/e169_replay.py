"""E169: replay the saved raw Freerouting sessions (E168 arm A) with legacy / fixed / no widen.
usage: e169_replay.py -> runs/builder/e169/replay.json"""
import json, shutil, sys
from multiprocessing import Pool
from pathlib import Path
sys.path.insert(0, ".")
from eval import kicad_py, drc, metrics
from router.fr_keepout import keepout, legalize
E8 = Path("runs/builder/e168").resolve()
OUT = Path("runs/builder/e169").resolve()


def count(rt, inp):
    r = drc.run(rt, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
    viol = r["report"]["violations"]
    k = {"track_track": 0, "track_pad": 0, "other_clear": 0, "track_width": 0}
    for v in viol:
        if v["severity"] != "error":
            continue
        if v["type"] == "track_width":
            k["track_width"] += 1
        elif v["type"] == "clearance":
            d = [i["description"].split()[0] for i in v["items"]]
            key = "track_track" if d == ["Track", "Track"] else "track_pad" if sorted(d) == ["Pad", "Track"] else "other_clear"
            k[key] += 1
    return {"errors": r["errors"], "shorts": r["shorts"], "opens": r["unconnected"], **k}


def job(a):
    board, mode = a
    src = E8 / f"{board}-A"
    out = OUT / f"{board}-{mode}"
    out.mkdir(parents=True, exist_ok=True)
    w = src / "work"
    for f in src.glob("input.*"):
        shutil.copy(f, out / f.name)
    inp = out / "input.kicad_pcb"
    dsn = (w / "board.dsn").read_text()
    txt, _ = keepout.clamp_ses((w / "raw.ses").read_text(), 0.0)
    n = 0
    if mode != "none":
        txt, n = keepout.widen_ses_to_class(txt, dsn, legacy=(mode == "legacy"))
    ses = out / "board.ses"
    ses.write_text(txt)
    rt = out / "routed.kicad_pcb"
    kicad_py.run("import-ses", w / "board.kicad_pcb", ses, rt)
    for ext in (".kicad_pro", ".kicad_dru"):
        if (out / ("input" + ext)).exists():
            shutil.copy(out / ("input" + ext), out / ("routed" + ext))
    res = {"board": board, "mode": mode, "widened": n, "before": count(rt, inp)}
    lg = legalize.legalize(rt, inp)
    res["legalize_deleted"] = lg["deleted"]
    res["after"] = count(rt, inp)
    return res


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [(b, m) for b in ("ExG", "P8000") for m in ("none", "legacy", "fixed")]
    with Pool(6) as p:
        res = p.map(job, jobs)
    (OUT / "replay.json").write_text(json.dumps({"replay": res}, indent=1))
    for r in res:
        print(r["board"], r["mode"], r["widened"], r["before"], "->", r["after"], "del", r["legalize_deleted"])
