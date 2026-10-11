"""pcb-bq5 step 1: run router.search.place_search on the table boards, P0 and e2e checks, table.tsv.

    uv run python scripts/place_search_table.py [--jobs 2] [--only ID,...] [--no-e2e]
Resumable: a board with runs/builder/joint-search-v2/<id>/log.json is not run again. Prints one line.
"""
import argparse
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "runs/builder/joint-search-v2"
BOARDS = ["74Logic_SA_ADC_SA-ADC", "motor-3xdrv8833-hw_ver1", "RX5808_diversityModule",
          "1-Wire-Wing-pcb_1-Wire_Wing", "rgb-led_rgb-led-v2", "a123-battery-integration_BCM",
          "cat-trainer_teensy_base_pcb", "QRPCard_QRPCard", "Biscay_Blueeye_sipm-comp"]
CONTROLS = {"QRPCard_QRPCard", "Biscay_Blueeye_sipm-comp"}


def sh(cmd, limit):
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=limit)
    return p.returncode, p.stdout, p.stderr


def board(b):
    d = RUN / b
    d.mkdir(parents=True, exist_ok=True)
    src = ROOT / "data/boards/placement" / b
    lg = d / "log.json"
    if not lg.exists():
        t0 = time.time()
        rc, o, e = sh([sys.executable, "-m", "router.search.place_search", str(src / "input.kicad_pcb"),
                       str(src / "fixed.json"), str(d / "out.kicad_pcb"), "--budget-s", "300",
                       "--work", str(d / "work")], 400)
        wall = round(time.time() - t0, 1)
        try:
            j = json.loads(o.strip().splitlines()[-1])
        except Exception:
            j = {"error": "no json", "rc": rc, "stderr": e[-300:]}
        j["wall_s"] = wall
        lg.write_text(json.dumps(j))
    j = json.loads(lg.read_text())
    if (d / "out.kicad_pcb").exists() and "p0" not in j:
        rc, o, e = sh([sys.executable, "-m", "eval.placement", str(src / "input.kicad_pcb"),
                       str(d / "out.kicad_pcb"), str(src / "fixed.json")], 600)
        try:
            j["p0"] = json.loads(o.strip().splitlines()[-1])["P0_ok"]
        except Exception:
            j["p0"] = None
        txt = (d / "out.kicad_pcb").read_text()
        j["has_track_or_via"] = ("(segment" in txt) or ("(via" in txt) or ("(arc" in txt)
        lg.write_text(json.dumps(j))
    return b, j


def e2e(b, which, placed, src):
    wd = RUN / b / ("e2e-" + which)
    rj = wd / "row.json"
    if not rj.exists():
        wd.mkdir(parents=True, exist_ok=True)
        rc, o, e = sh(["uv", "run", "python", "-m", "eval.e2e", str(src / "input.kicad_pcb"),
                       str(src / "fixed.json"), str(placed), str(wd)], 900)
        try:
            rj.write_text(o.strip().splitlines()[-1])
        except Exception:
            rj.write_text(json.dumps({"error": (e or o)[-300:]}))
    return json.loads(rj.read_text())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--only", default="")
    ap.add_argument("--no-e2e", action="store_true")
    a = ap.parse_args()
    ids = [b for b in BOARDS if not a.only or b in a.only.split(",")]
    with ThreadPoolExecutor(a.jobs) as ex:
        res = dict(ex.map(board, ids))
    rows = []
    for b in ids:
        j = res[b]
        src = ROOT / "data/boards/placement" / b
        tr = {t["setting"]: t for t in j.get("trials", [])}
        s0 = tr.get("v4-spread2", {})
        changed = j.get("returned") not in (None, "v4-spread2")
        r0 = r1 = None
        if changed and not a.no_e2e:
            r0 = e2e(b, "state0", RUN / b / "work/s0/placed.kicad_pcb", src)
            r1 = e2e(b, "returned", RUN / b / "out.kicad_pcb", src)
        f = lambda r: "" if not r else "%s/%s/%s" % (r.get("T2"), r.get("T3"), r.get("clean"))
        rows.append([b, str(s0.get("value")), str(s0.get("route_s")), "; ".join(
            "%s:%s:%s:%s" % (k, t.get("status"), t.get("value"), t.get("route_s"))
            for k, t in tr.items() if k != "v4-spread2"), str(j.get("returned")), str(j.get("wall_s")),
            str(j.get("p0")), f(r0), f(r1)])
    hdr = ["board", "state0_value", "state0_route_s", "trials(setting:status:value:route_s)", "returned",
           "wall_s", "P0", "e2e_state0 T2/T3/clean", "e2e_returned T2/T3/clean"]
    (RUN / "table.tsv").write_text("\n".join("\t".join(r) for r in [hdr] + rows) + "\n")
    print(json.dumps({"boards": len(rows), "table": "runs/builder/joint-search-v2/table.tsv"}))


if __name__ == "__main__":
    main()
