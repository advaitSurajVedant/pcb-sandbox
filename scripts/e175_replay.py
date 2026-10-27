"""E175 step 1: replay saved 120-channel plan session (board.ses) through import + legalize.
modes: saved (as stored), legacy, fixed. -> runs/builder/e175/replay.json"""
import json, re, shutil, sys
from multiprocessing import Pool
from collections import Counter
from pathlib import Path
sys.path.insert(0, ".")
from eval import kicad_py, drc, metrics
from router.fr_keepout import keepout, legalize
from eval import sexpr
SRC = Path("runs/e143/e161/pcbench__kitspace_120-channel-test-board/e161-plan/fr-work").resolve()
OUT = Path("runs/builder/e175").resolve()


def stats(rt, inp):
    r = drc.run(rt, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
    c = Counter(v["type"] for v in r["report"]["violations"] if v["severity"] == "error")
    return {"errors": r["errors"], "shorts": r["shorts"], "opens": r["unconnected"], "types": dict(c)}, r


def job(mode):
    out = OUT / mode
    out.mkdir(parents=True, exist_ok=True)
    inp = out / "input.kicad_pcb"
    shutil.copy(SRC / "input.kicad_pcb", inp)
    for e in (".kicad_pro", ".kicad_dru"):
        if (SRC / ("input" + e)).exists():
            shutil.copy(SRC / ("input" + e), out / ("input" + e))
    txt = (SRC / "board.ses").read_text()
    n = 0
    if mode != "saved":
        txt, n = keepout.widen_ses_to_class(txt, (SRC / "board.dsn").read_text(), legacy=(mode == "legacy"))
    ses = out / "board.ses"
    ses.write_text(txt)
    rt = out / "routed.kicad_pcb"
    kicad_py.run("import-ses", SRC / "board.kicad_pcb", ses, rt)
    for e in (".kicad_pro", ".kicad_dru"):
        if (out / ("input" + e)).exists():
            shutil.copy(out / ("input" + e), out / ("routed" + e))
    res = {"mode": mode, "widened": n}
    res["before"], rep = stats(rt, inp)
    base = legalize._uuids(sexpr.parse_file(inp))
    routed = legalize._uuids(sexpr.parse_file(rt)) - base
    src = Counter()
    sf = []
    for v in rep["report"]["violations"]:
        if v["severity"] != "error":
            continue
        its = v.get("items") or []
        hit = [i for i in its if i.get("uuid") in routed]
        s = "FR" if its and len(hit) == len(its) else "mixed" if hit else "planner/other"
        src[v["type"] + "|" + s] += 1
        m = re.search(r"min ([\d.]+) mm; actual ([\d.]+)", v.get("description", ""))
        if m:
            sf.append(round((float(m.group(1)) - float(m.group(2))) * 1000))
    res["viol_src"] = dict(src)
    sf.sort()
    res["shortfall_um"] = sf[:: max(1, len(sf) // 15)]
    lg = legalize.legalize(rt, inp)
    res["legalize_deleted"] = lg["deleted"]
    res["history"] = lg["history"]
    res["after"], _ = stats(rt, inp)
    return res


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    with Pool(3) as p:
        rs = p.map(job, ["saved", "legacy", "fixed"])
    json.dump(rs, open(OUT / "replay.json", "w"), indent=1)
    for r in rs:
        print(r["mode"], r["widened"], "before", r["before"]["opens"], r["before"]["errors"], "del",
              r["legalize_deleted"], "after", r["after"]["opens"], r["after"]["errors"], r["after"]["shorts"])
