"""pcb-0suz wave: one input (side P or H, board), C x2 and G x2 routed at once (4 routes, pinned CPUs 8-15,24-31),
then scored. usage: fr_clr_wave.py SIDE BOARD. Appends rows to runs/builder/fr-clearance-trial/trial.tsv."""
import hashlib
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

OUT = ROOT / "runs/builder/fr-clearance-trial"
SRC = {"P": ROOT / "runs/eval/joint-search-v2-place-v1-p1/place-v1", "H": ROOT / "runs/eval/place-v1-reference-v21-e6/place-v1"}
COLS = ["board", "side", "arm", "rep", "load1", "wall_s", "fr_unrouted", "errors_per_pass", "deleted_per_pass",
        "legalize_deleted", "reroute_after", "remaining_s", "first_pass_mask_track_pad", "T2", "unconnected_legal",
        "deleted_copper", "error_types", "min_clr_board_dsn", "min_clr_p2_dsns"]


def firstclr(p):
    m = re.search(r"\(clearance\s+([\d.]+)", p.read_text(errors="replace"))
    return float(m.group(1)) if m else None


def mask_track_pad(w):
    b = w / "fr-work"
    if not (b / "input.kicad_pcb").exists():
        return "NA"
    tmp = w / "firstpass"
    tmp.mkdir(exist_ok=True)
    bd = tmp / "board.kicad_pcb"
    shutil.copyfile(b / "input.kicad_pcb", bd)
    for ext in (".kicad_pro", ".kicad_dru"):
        if (b / f"input{ext}").exists():
            shutil.copyfile(b / f"input{ext}", bd.with_suffix(ext))
    o = tmp / "out.kicad_pcb"
    kicad_py.run("import-ses", bd, b / "board.ses", o)
    r = drc.run(o, rules_from=b / "input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
    n = 0
    for v in r["report"].get("violations") or []:
        if v.get("type") == "solder_mask_bridge" and v.get("severity") == "error":
            d = " ".join((i.get("description") or "").lower() for i in v.get("items") or [])
            if "track" in d:
                n += 1
    return n


def main():
    side, board = sys.argv[1:3]
    base = OUT / side / board
    src = SRC[side] / board / "placed.kicad_pcb"
    arms = [("C", 1), ("C", 2), ("G", 1), ("G", 2)]
    load1 = {}
    procs = {}
    for arm, rep in arms:
        d = base / f"{arm}{rep}"
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True)
        shutil.copyfile(src, d / "placed.kicad_pcb")
        for ext in (".kicad_pro", ".kicad_dru"):
            if src.with_suffix(ext).exists():
                shutil.copyfile(src.with_suffix(ext), d / f"placed{ext}")
        load1[(arm, rep)] = os.getloadavg()[0]
        t0 = time.monotonic()
        log = open(d / "router.log", "w")
        p = subprocess.Popen([sys.executable, "scripts/pinrun.py", sys.executable, "scripts/fr_clr_route.py", arm,
                              str(d / "placed.kicad_pcb"), str(d / "routed.kicad_pcb")], cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
        procs[(arm, rep)] = (p, t0)
    wall = {}
    for k, (p, t0) in procs.items():
        p.wait()
        wall[k] = round(time.monotonic() - t0, 1)
    rows = []
    for arm, rep in arms:
        d = base / f"{arm}{rep}"
        info = {}
        for ln in (d / "router.log").read_text(errors="replace").splitlines():
            if ln.startswith("{"):
                info = json.loads(ln)
        lg = info.get("legalize", {})
        hist = lg.get("history", [])
        sc = {}
        routed = d / "routed.kicad_pcb"
        if routed.exists():
            try:
                t = metrics.tiers(d / "placed.kicad_pcb", routed, wall[(arm, rep)])
                dt = t.get("detail", {})
                sc = {"T2": t.get("T2_legal_completion"), "unconnected_legal": dt.get("unconnected_legal"),
                      "deleted_copper": dt.get("deleted_copper"), "error_types": json.dumps(dt.get("error_types"))}
            except Exception as e:  # noqa: BLE001
                sc = {"T2": "ERR " + str(e)[:80]}
        try:
            mp = mask_track_pad(d)
        except Exception as e:  # noqa: BLE001
            mp = "ERR " + str(e)[:60]
        w = d / "fr-work"
        p2 = sorted(w.glob("p2-*.dsn"))
        row = {"board": board, "side": side, "arm": arm, "rep": rep, "load1": round(load1[(arm, rep)], 2),
               "wall_s": wall[(arm, rep)], "fr_unrouted": (info.get("fr_final") or {}).get("unrouted"),
               "errors_per_pass": ",".join(str(h.get("errors")) for h in hist),
               "deleted_per_pass": ",".join(str(h.get("deleted")) for h in hist), "legalize_deleted": lg.get("deleted"),
               "reroute_after": json.dumps((info.get("reroute") or {}).get("after")),
               "remaining_s": (info.get("reroute") or {}).get("remaining_s"), "first_pass_mask_track_pad": mp,
               "min_clr_board_dsn": firstclr(w / "board.dsn") if (w / "board.dsn").exists() else None,
               "min_clr_p2_dsns": ",".join(str(firstclr(x)) for x in p2), **sc}
        rows.append(row)
    tsv = OUT / "trial.tsv"
    new = not tsv.exists()
    with open(tsv, "a") as f:
        if new:
            f.write("\t".join(COLS) + "\n")
        for r in rows:
            f.write("\t".join(str(r.get(c, "")) for c in COLS) + "\n")
    if side == "P" and board.startswith("1-Wire-Wing"):
        stored = ROOT / "runs/eval/joint-search-v2-place-v1-p1/place-v1" / board / "fr-work/board.dsn"
        h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()  # noqa: E731
        print("check0 C1 board.dsn sha equal to stored:", h(base / "C1/fr-work/board.dsn") == h(stored))
    print(json.dumps([{k: r.get(k) for k in ("arm", "rep", "wall_s", "unconnected_legal", "T2", "legalize_deleted",
                                               "first_pass_mask_track_pad")} for r in rows]))


main()
