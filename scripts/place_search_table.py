"""pcb-bq5: run router.search.place_search on place-v1 boards, P0 and e2e checks, table.tsv.

    uv run python scripts/place_search_table.py [--jobs 2] [--only ID,...] [--no-e2e] [--out DIR] [--pair 1]
Resumable: a board with <out>/<id>/log.json is not run again (e2e rows likewise). Prints one line.
Default --out is the step 1b folder (runs/builder/joint-search-v2). e2e (the scorer's routing of the returned
placement) runs only where the returned sha256 differs from placement-v4's stored sha256.placed; elsewhere the
e2e column is placement-v4's stored row, marked "stored".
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
V4_ROWS = ROOT / "runs/eval/placement-v4-place-v1-p1/place-v1/rows.jsonl"
BOARDS = ["74Logic_SA_ADC_SA-ADC", "motor-3xdrv8833-hw_ver1", "RX5808_diversityModule",
          "1-Wire-Wing-pcb_1-Wire_Wing", "rgb-led_rgb-led-v2", "a123-battery-integration_BCM",
          "cat-trainer_teensy_base_pcb", "QRPCard_QRPCard", "Biscay_Blueeye_sipm-comp",
          "PWRmeter_PWMeter", "two-daisy-chained-shift-registers_two-shift-registers"]
CONTROLS = {"QRPCard_QRPCard", "Biscay_Blueeye_sipm-comp", "PWRmeter_PWMeter",
            "two-daisy-chained-shift-registers_two-shift-registers"}
PAIR = 1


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
                       "--work", str(d / "work"), "--pair", str(PAIR)], 400)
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


def e2e(b, placed, src):
    wd = RUN / b / "e2e-returned"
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
    global RUN, PAIR
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--only", default="")
    ap.add_argument("--no-e2e", action="store_true")
    ap.add_argument("--out", default="")
    ap.add_argument("--pair", type=int, default=1)
    a = ap.parse_args()
    if a.out:
        RUN = (ROOT / a.out).resolve()
    PAIR = a.pair
    only = [x for x in a.only.split(",") if x]
    ids = only or BOARDS
    v4 = {}
    for line in open(V4_ROWS):
        r = json.loads(line)
        t = r.get("tiers", {})
        v4[r["board"]] = (r["sha256"]["placed"], t.get("T2_legal_completion"), t.get("T3_drc_errors"),
                          t.get("clean_pass"))
    with ThreadPoolExecutor(a.jobs) as ex:
        res = dict(ex.map(board, ids))
    ids = [b for b in BOARDS if b in res or (RUN / b / "log.json").exists()]   # the table has every board done so far
    res = dict(board(b) for b in ids)
    rows = []
    for b in ids:
        j = res[b]
        src = ROOT / "data/boards/placement" / b
        tr = {t["setting"]: t for t in j.get("trials", [])}
        out_sha = j.get("out_sha")
        same = out_sha == v4[b][0]
        if same:
            e = "stored"
            row = {"T2": v4[b][1], "T3": v4[b][2], "clean": v4[b][3]}
        elif a.no_e2e:
            e, row = "not run", {}
        else:
            e, row = "e2e", e2e(b, RUN / b / "out.kicad_pcb", src)
        per = "; ".join("%s:%s:val=%s:route=%s:valsec=%s:start=%s:end=%s:killed=%s" % (
            k, t.get("status"), t.get("value"), t.get("route_s"), t.get("value_s"), t.get("start_s"), t.get("end_s"),
            t.get("killed")) for k, t in tr.items())
        rows.append([b, "control" if b in CONTROLS else "", str(j.get("returned")), per, str(j.get("seconds")),
                     str(j.get("wall_s")), "yes" if same else "no", str(j.get("p0")),
                     str(j.get("has_track_or_via")), e, "%s/%s/%s" % (row.get("T2"), row.get("T3"), row.get("clean")),
                     "%s/%s/%s" % v4[b][1:]])
    hdr = ["board", "role", "returned", "per_state", "search_s", "wall_s", "sha_eq_v4", "P0", "track_or_via",
           "e2e_source", "returned_T2/T3/clean", "v4_stored_T2/T3/clean"]
    (RUN / "table.tsv").write_text("\n".join("\t".join(r) for r in [hdr] + rows) + "\n")
    print(json.dumps({"boards": len(rows), "table": str((RUN / "table.tsv").relative_to(ROOT))}))


if __name__ == "__main__":
    main()
