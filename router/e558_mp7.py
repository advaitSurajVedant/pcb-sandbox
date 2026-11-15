"""E558 s2 (diagnose, no router change, not a suite version): re-run v71's first Freerouting call on a COPY of a
finished run's fr-work/board.dsn, same command line except `-mp N` and a job timeout the clock can't reach, then import
the .ses like v71 (clamp_ses + kicad_py import-ses) and classify the import with both classifiers.

usage: python -m router.e558_mp7 <s0 dir of a v71 run> <tag> [--mp 7] [--job-s 17838]
Output: runs/builder/e558/s2/<tag>/summary.json (+ work files beside it). Never writes into the source run.
Classifiers: (a) E556/E557 one: eval.drc with the input board's rules (scripts/e554_drc.py way) on the imported board:
shorting_items = through-pad overlaps (baseline Aleste 36), all conflict breaks (baseline 112); (b) kicad-cli DRC with the
run's routed.kicad_pro/.dru (scripts/e558_drc.sh way; baseline Aleste 34 = 19 clearance, 9 shorts, 6 hole).
"""
import argparse
import collections
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import drc, kicad_py, metrics  # noqa: E402
from eval.baselines import freerouting as base  # noqa: E402
from router.fr_keepout import keepout  # noqa: E402

CONFLICT = ("clearance", "shorting_items", "hole_clearance")
PASS = re.compile(r"pass #(\d+) .*?completed in ([\d.]+) seconds with score ([\d.]+) \((\d+) unrouted and (\d+) violations\)")


def classify_eval(board: pathlib.Path, rules_dir: pathlib.Path, work: pathlib.Path) -> dict:
    """E556/E557 way: eval.drc with the input board's rules and the scorer's severity policy."""
    w = work / "evaldrc"
    shutil.rmtree(w, ignore_errors=True)
    w.mkdir(parents=True)
    shutil.copyfile(board, w / "01-import.kicad_pcb")
    for ext in (".kicad_pro", ".kicad_dru"):
        shutil.copyfile(rules_dir / f"input{ext}", w / f"01-import{ext}")
        shutil.copyfile(rules_dir / f"input{ext}", w / f"input{ext}")
    shutil.copyfile(rules_dir / "input.kicad_pcb", w / "input.kicad_pcb")
    rep = drc.run(w / "01-import.kicad_pcb", rules_from=w / "input.kicad_pcb",
                  severity_overrides=metrics.POLICY, return_report=True)["report"]
    vs = rep.get("violations", [])
    types = collections.Counter(v.get("type") for v in vs)
    conflicts = [v for v in vs if v.get("type") in CONFLICT]
    return {"types": dict(types.most_common(8)), "conflicts": len(conflicts),
            "through_pad_overlaps": types.get("shorting_items", 0)}


def classify_cli(board: pathlib.Path, rules_dir: pathlib.Path, work: pathlib.Path) -> dict:
    """E558 s1 way: kicad-cli DRC with the run's routed project/rules (scripts/e558_drc.sh, e558_classes.py)."""
    w = work / "cli"
    shutil.rmtree(w, ignore_errors=True)
    w.mkdir(parents=True)
    shutil.copyfile(board, w / "routed.kicad_pcb")
    for ext in (".kicad_pro", ".kicad_dru"):
        shutil.copyfile(rules_dir / f"routed{ext}", w / f"routed{ext}")
    js = work / "drc_cli.json"
    subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-all", "--units", "mm",
                    "-o", str(js), str(w / "routed.kicad_pcb")], capture_output=True, text=True, timeout=1200)
    d = json.load(open(js))["violations"]
    rows = [x for x in d if x["type"] in CONFLICT]
    typ = collections.Counter(x["type"] for x in rows)
    ov = 0
    pth = set()
    for x in rows:
        a = re.search(r"actual ([\d.]+)", x["description"])
        if x["type"] == "shorting_items" or (a and float(a.group(1)) == 0.0):
            ov += 1
        pth.update(i["uuid"] for i in x["items"] if i["description"].startswith("PTH pad"))
    return {"breaks": len(rows), "types": dict(typ), "overlap0": ov, "pth_pads_hit": len(pth)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("s0")
    ap.add_argument("tag")
    ap.add_argument("--mp", type=int, default=7)
    ap.add_argument("--job-s", type=int, default=17838)
    a = ap.parse_args()
    src = pathlib.Path(a.s0).resolve()
    out_dir = ROOT / "runs/builder/e558/s2" / a.tag
    work = out_dir / "work"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    fw = src / "fr-work"
    for f in ("board.dsn", "board.kicad_pcb", "board.kicad_pro", "board.kicad_dru"):
        shutil.copyfile(fw / f, work / f)
    cl = json.loads([ln for ln in (src / "candidate.log").read_text().splitlines() if ln.startswith("{")][0])
    # same command line as router/fr_keepout/__main__.py (first call): -mt, job_timeout, fanout switch, extra args
    cmd = [str(base.FREEROUTING), "-de", "board.dsn", "-do", "board.ses", "-mt", str(base.THREADS),
           f"--router.job_timeout={base._hms(a.job_s)}"]
    if cl.get("no_fanout"):
        cmd.append("--router.fanout.enabled=false")
    cmd += list(cl.get("extra_fr_args") or []) + ["-mp", str(a.mp)]
    t0 = time.monotonic()
    exit_state = "ok"
    with open(work / "freerouting.log", "w") as log:
        try:
            subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, timeout=a.job_s * 1.05 + 120, cwd=work)
        except subprocess.TimeoutExpired:
            exit_state = "killed"
    fr_s = round(time.monotonic() - t0, 1)
    logt = (work / "freerouting.log").read_text(errors="replace")
    passes = [dict(n=int(m[0]), s=float(m[1]), score=float(m[2]), unrouted=int(m[3]), violations=int(m[4]))
              for m in PASS.findall(logt)]
    fin = re.search(r"Auto-routing stage completed( with timeout)?:.*?\((\d+) unrouted and (\d+) violations\)", logt)
    info = {"tag": a.tag, "cmd": cmd[1:], "mp": a.mp, "job_timeout_s": a.job_s, "fr_s": fr_s, "fr_exit": exit_state,
            "passes_done": len(passes), "passes": passes,
            "ended_on_own": bool(fin) and not fin.group(1), "stage_completed_line": bool(fin),
            "unrouted_final": int(fin.group(2)) if fin else None,
            "violations_final": int(fin.group(3)) if fin else None,
            "unrouted_after_pass_mp": next((p["unrouted"] for p in passes if p["n"] == a.mp), None)}
    ses = work / "board.ses"
    if not (ses.exists() and ses.stat().st_size > 0):
        info["error"] = "no session"
    else:
        txt, info["ses_widened"] = keepout.clamp_ses(ses.read_text(), cl["minima"]["min_track_width"])
        if info["ses_widened"]:
            ses.write_text(txt)
        imp = work / "imported.kicad_pcb"
        res = kicad_py.run("import-ses", work / "board.kicad_pcb", ses, imp)
        info["import"] = {k: v for k, v in res.items() if k != "ok"}
        info["eval_classifier"] = classify_eval(imp, src, work)
        info["cli_classifier"] = classify_cli(imp, src, work)
        info["baseline_v71_cut"] = {"through_pad_overlaps": 36, "conflicts": 112, "fr_final_violations": 178,
                                    "cli_breaks": 34, "cli_overlap0": 9, "note": "Aleste only"}
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "summary.json").write_text(json.dumps(info, indent=1))
    print(json.dumps({k: info.get(k) for k in ("tag", "passes_done", "ended_on_own", "unrouted_final",
                                               "violations_final", "eval_classifier", "cli_classifier", "error")}))


if __name__ == "__main__":
    main()
