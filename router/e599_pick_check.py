"""E599 pick check (pcb-q9b90): the pipeline's own placement pick, not pinned, on the 6 record-clean boards whose
record variant is not state0. Pick mode = the record's placer argv (place_search --budget-s 300 --v4 --wide, trial
router v21, pair=1) + --copper-contact. v74 routes only the returned layout (as router/e599_pipeline_launch.py).
Per board: searches (1; 3 on WeatherSpot/Driverino/rgb-strip whose pick depends on route timing); each distinct
returned sha is routed (1 run if it equals the record sha; 3 runs otherwise). Rows -> runs/e599/pick_check.jsonl.
Resumable. usage: uv run python router/e599_pick_check.py [--boards a,b] [--budget-s S] [--search-s 300] [--out runs/e599]"""
import argparse
import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from router import e589_launch as L  # noqa: E402
from router import e597_loop_launch as E  # noqa: E402
from router.search import place_search as ps  # noqa: E402

R = ROOT / "runs/eval/joint-search-v5-place-v2-rs2-e12-pin40-r1/place-v2-rs2"
BOARDS = {"ThinkerShield_ThinkerShield": 1, "bee-light-measurement-matrix_bee-light-measurement-matrix": 1,
          "fan_controller_fan_controller": 1, "WeatherSpot_Weather_station_unit": 3,
          "kitspace_Driverino-Shield": 3, "rgb-strip-controller__autosave-rgb-strip": 3}


def clean(r):
    return r["opens"] == 0 and not r["shorts"] and not r["drc"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--boards", default="")
    ap.add_argument("--budget-s", type=int, default=0, help="dry run: override route budget")
    ap.add_argument("--search-s", type=float, default=300.0, help="dry run: placement search budget")
    ap.add_argument("--out", default="runs/e599")
    a = ap.parse_args()
    os.environ["PCB_STAGES"] = "1"
    out = ROOT / a.out
    L.OUT = out
    f = out / "pick_check.jsonl"
    rows = [json.loads(x) for x in open(f)] if f.is_file() else []
    only = set(filter(None, a.boards.split(",")))

    def emit(r):
        rows.append(r)
        with open(f, "a") as fh:
            fh.write(json.dumps(r) + "\n")
        print(json.dumps({k: r.get(k) for k in ("board", "kind", "search", "variant", "sha", "same_sha", "opens",
                                                "shorts", "drc", "route_s")}), flush=True)

    for b, nsearch in BOARDS.items():
        if only and b not in only:
            continue
        d = next(R.glob(b[:12] + "*"))
        pl = d / "place"
        rec = json.loads((pl / "placer.log").read_text().splitlines()[0])
        rec_sha = rec["out_sha"]
        for s in range(nsearch):
            if any(r["board"] == b and r["kind"] == "search" and r["search"] == s for r in rows):
                continue
            wd = out / "pick" / b / ("s%d" % s)
            if wd.exists():
                shutil.rmtree(wd)
            wd.mkdir(parents=True)
            lay = wd / "placed.kicad_pcb"
            log = ps.search(str(pl / "input.kicad_pcb"), str(pl / "fixed.json"), str(lay), a.search_s,
                            str(wd / "work"), pair=True, copper_contact=True, v4=True, wide=True,
                            trial_router="v21", open_moves=False, pin_rows=False)
            sh = ps.sha(lay)
            emit({"board": b, "kind": "search", "search": s, "variant": log.get("returned"), "sha": sh,
                  "record_sha": rec_sha, "record_variant": rec["returned"], "same_sha": sh == rec_sha,
                  "value": log.get("value"), "seconds": log.get("seconds"), "dir": str(wd.relative_to(ROOT))})
        seen = {}
        for r in [x for x in rows if x["board"] == b and x["kind"] == "search"]:
            seen.setdefault(r["sha"], r)
        for sh, r in seen.items():
            n = 1 if r["same_sha"] else 3
            for i in range(n):
                if any(x["board"] == b and x["kind"] == "route" and x["sha"] == sh and x["run"] == i for x in rows):
                    continue
                res = E.route(b, "PICK-" + sh[:6], i, ROOT / r["dir"], "pick", out, a.budget_s)
                emit({"board": b, "kind": "route", "run": i, "sha": sh, "variant": r["variant"],
                      "record_sha": rec_sha, "same_sha": r["same_sha"], "opens": res["opens"], "shorts": res["shorts"],
                      "drc": res["drc"], "route_s": res["route_s"], "causes": res.get("causes")})


if __name__ == "__main__":
    main()
