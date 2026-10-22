"""pcb-g1np (informational): per small board, tidy numbers (Referee's tidy_numbers) of the kept pass and of the stored
second pass (via2), the second pass's suite-way clean, and the router log's via counts. -> runs/builder/tidy-small-r3/cache.json"""
import json
import os
import shutil
import sys
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scoreboard" / "tools"))
from eval import metrics, structure  # noqa: E402
from tidy_numbers import numbers  # noqa: E402

V1 = ROOT / "runs/builder/tidy-small-v1"
OUT = ROOT / "runs/builder/tidy-small-r3"
REC = json.loads((ROOT / "eval/structure_records/dev-v2-rs2.json").read_text())["boards"]


def src(b):
    for s in ("step7", "step4"):
        if (V1 / s / "on" / b / "routed.kicad_pcb").is_file():
            return V1 / s / "on" / b
    return None


def work(b):
    pb = f"pcbench__{b}"
    d = src(b)
    c = REC[pb]["record"]["c_mm"]
    r = {"board": b, "src": str(d.relative_to(ROOT)) if d else None}
    if d is None:
        return r
    lg = (d / "run.log").read_text(errors="replace")
    i = lg.rfind("via-price-second:")
    try:
        r["log"] = json.loads(lg[i + 17:].splitlines()[0])
    except Exception:
        r["log"] = {}
    r["kept_nums"] = numbers(structure.read_board(d / "routed.kicad_pcb"), c)
    v2 = d / "via2" / "routed.kicad_pcb"
    if v2.is_file():
        sc = OUT / "via2s" / b
        sc.mkdir(parents=True, exist_ok=True)
        for f in ("input.kicad_pcb", "input.kicad_pro", "input.kicad_dru", "input.rules.json", "input.designer.json",
                  "input.required.json"):
            if (d / f).is_file():
                shutil.copyfile(d / f, sc / f)
        shutil.copyfile(v2, sc / "routed.kicad_pcb")
        shutil.copyfile(d / "input.kicad_dru", sc / "routed.kicad_dru")
        shutil.copyfile(d / "input.kicad_pro", sc / "routed.kicad_pro")
        t = metrics.tiers(sc / "input.kicad_pcb", sc / "routed.kicad_pcb", 600)
        r["v2_clean"] = bool(t.get("clean_pass"))
        r["v2_nums"] = numbers(structure.read_board(sc / "routed.kicad_pcb"), c)
    return r


if __name__ == "__main__":
    os.sched_setaffinity(0, set(range(8)) | set(range(16, 24)))
    rows = [json.loads(l) for l in (ROOT / "runs/referee/pcb-932l/numbers.jsonl").read_text().splitlines()]
    small = sorted({r["board"][9:] for r in rows if r.get("band") == "small"})
    OUT.mkdir(parents=True, exist_ok=True)
    with Pool(8) as p:
        res = p.map(work, small)
    (OUT / "cache.json").write_text(json.dumps(res))
    print(len(res), sum(1 for r in res if "v2_nums" in r), sum(1 for r in res if r.get("v2_clean")))
