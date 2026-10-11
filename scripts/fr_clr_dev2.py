"""pcb-ll1p: dev-v2 wave. usage: fr_clr_dev2.py route|score BOARD CLASS GVALUE. route: C x2, G x2 at once (pinned);
score: the 4 outputs scored in parallel, rows appended to runs/builder/fr-clearance-trial/dev-v2/trial.tsv."""
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "runs/builder/fr-clearance-trial/dev-v2"
SRC = ROOT / "runs/eval/fr-keepout@v21-e6-aa1/dev-v2"
ARMS = [("C", 1), ("C", 2), ("G", 1), ("G", 2)]
COLS = ["board", "class", "arm", "rep", "G", "load1", "wall_s", "fr_unrouted", "errors_per_pass", "deleted_per_pass",
        "legalize_deleted", "reroute_after", "remaining_s", "first_pass_mask_track_pad", "T2", "unconnected_legal",
        "deleted_copper", "T3_errors", "error_types", "min_clr_board_dsn", "min_clr_p2_dsns"]


def minclr(files):
    v = []
    for f in files:
        v += [float(x) for x in re.findall(r"\(clearance ([\d.]+)\)", f.read_text(errors="replace"))]
    return min(v) if v else None


def route(board, cls, g):
    base = OUT / board
    src = SRC / board / "s0"
    meta = {}
    procs = {}
    for arm, rep in ARMS:
        d = base / f"{arm}{rep}"
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
        for ext in (".kicad_pcb", ".kicad_pro"):
            shutil.copyfile(src / f"input{ext}", d / f"input{ext}")
        meta[f"{arm}{rep}"] = {"load1": round(os.getloadavg()[0], 2)}
        log = open(d / "router.log", "w")
        cmd = [sys.executable, "scripts/pinrun.py", sys.executable, "scripts/fr_clr_route.py", arm,
               str(d / "input.kicad_pcb"), str(d / "routed.kicad_pcb"), str(g)]
        procs[f"{arm}{rep}"] = (subprocess.Popen(cmd, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT), time.monotonic())
    for k, (p, t0) in procs.items():
        p.wait()
        meta[k]["wall_s"] = round(time.monotonic() - t0, 1)
    (base / "meta.json").write_text(json.dumps(meta))
    print(json.dumps(meta))


def score_one(args):
    from eval import drc, kicad_py, metrics
    board, arm, rep, wall = args
    d = OUT / board / f"{arm}{rep}"
    sc = {}
    routed = d / "routed.kicad_pcb"
    if routed.exists():
        try:
            t = metrics.tiers(d / "input.kicad_pcb", routed, wall)
            dt = t.get("detail", {})
            et = dt.get("error_types") or {}
            sc = {"T2": t.get("T2_legal_completion"), "unconnected_legal": dt.get("unconnected_legal"),
                  "deleted_copper": dt.get("deleted_copper"),
                  "T3_errors": sum(et.values()) if isinstance(et, dict) else None, "error_types": json.dumps(et)}
        except Exception as e:  # noqa: BLE001
            sc = {"T2": "ERR " + str(e)[:80]}
    b = d / "fr-work"
    mp = "NA"
    try:
        if (b / "board.ses").exists():
            tmp = d / "firstpass"
            tmp.mkdir(exist_ok=True)
            bd = tmp / "board.kicad_pcb"
            shutil.copyfile(b / "input.kicad_pcb", bd)
            for ext in (".kicad_pro", ".kicad_dru"):
                if (b / f"input{ext}").exists():
                    shutil.copyfile(b / f"input{ext}", bd.with_suffix(ext))
            o = tmp / "out.kicad_pcb"
            kicad_py.run("import-ses", bd, b / "board.ses", o)
            r = drc.run(o, rules_from=b / "input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
            mp = 0
            for v in r["report"].get("violations") or []:
                if v.get("type") == "solder_mask_bridge" and v.get("severity") == "error":
                    ds = " ".join((i.get("description") or "").lower() for i in v.get("items") or [])
                    if "track" in ds:
                        mp += 1
    except Exception as e:  # noqa: BLE001
        mp = "ERR " + str(e)[:60]
    info = {}
    for ln in (d / "router.log").read_text(errors="replace").splitlines():
        if ln.startswith("{"):
            info = json.loads(ln)
    lg = info.get("legalize", {})
    hist = lg.get("history", [])
    return {"fr_unrouted": (info.get("fr_final") or {}).get("unrouted"),
            "errors_per_pass": ",".join(str(h.get("errors")) for h in hist),
            "deleted_per_pass": ",".join(str(h.get("deleted")) for h in hist), "legalize_deleted": lg.get("deleted"),
            "reroute_after": json.dumps((info.get("reroute") or {}).get("after")),
            "remaining_s": (info.get("reroute") or {}).get("remaining_s"), "first_pass_mask_track_pad": mp,
            "min_clr_board_dsn": minclr([b / "board.dsn"]) if (b / "board.dsn").exists() else None,
            "min_clr_p2_dsns": minclr(sorted(b.glob("p2-*.dsn"))), **sc}


def score(board, cls, g):
    meta = json.loads((OUT / board / "meta.json").read_text())
    jobs = [(board, a, r, meta[f"{a}{r}"].get("wall_s", 0)) for a, r in ARMS]
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(score_one, jobs))
    tsv = OUT / "trial.tsv"
    new = not tsv.exists()
    with open(tsv, "a") as f:
        if new:
            f.write("\t".join(COLS) + "\n")
        for (b, a, r, w), x in zip(jobs, res):
            row = {"board": b, "class": cls, "arm": a, "rep": r, "G": g, "load1": meta[f"{a}{r}"]["load1"],
                   "wall_s": w, **x}
            f.write("\t".join(str(row.get(c, "")) for c in COLS) + "\n")
    print(json.dumps([[a, r, x.get("unconnected_legal"), x.get("T2"), x.get("legalize_deleted"),
                       x.get("first_pass_mask_track_pad"), x.get("min_clr_p2_dsns")] for (b, a, r, w), x in zip(jobs, res)]))


if __name__ == "__main__":
    mode, board, cls, g = sys.argv[1:5]
    (route if mode == "route" else score)(board, cls, float(g))
