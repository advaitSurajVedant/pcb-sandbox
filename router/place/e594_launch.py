"""E594 launcher (build only, never routes): any-board big-parts-first candidates -> real P0 per candidate.
Each candidate = bigfirst_any.candidates_any poses pinned in e589_launch.build_layout (today's placer fills the rest).
Writes runs/e594/<board>_p0.json: candidate id, params, p0, reasons, fill parts moved v FREE (> 0.5 mm).
usage: uv run python router/place/e594_launch.py [--board avr] [--limit N] [--only 0,3]"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from router import e589_launch as L  # noqa: E402
from router.place import bigfirst_any as G  # noqa: E402
from router.place import pcb_ops  # noqa: E402

L.OUT = ROOT / "runs/e594"


def moved(a, b, tol=0.5):
    return sorted(r for r in a if r in b and (abs(a[r][0] - b[r][0]) > tol or abs(a[r][1] - b[r][1]) > tol
                                                or abs((a[r][2] - b[r][2] + 180) % 360 - 180) > 1e-3))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--board", default="avr")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--only", default="")
    ap.add_argument("--setting", default="state0")
    a = ap.parse_args()
    name = L.BOARDS[a.board]
    S = L.V10 / name / "place"
    d = pcb_ops.dump(str(S / "input.kicad_pcb"), str(S / "fixed.json"))
    ch = G.chain(d)
    free = ROOT / "runs/e593/arms" / name / ("FREE-%s/placed.kicad_pcb" % a.setting)
    fpose = L.poses(free.read_text()) if free.is_file() else {}
    ours = {r: fpose[r][:3] for r in ch["big"] if r in fpose}
    cs = G.candidates_any(d, ours)
    ids = [int(x) for x in a.only.split(",") if x] or list(range(len(cs)))
    if a.limit:
        ids = ids[:a.limit]
    out = ROOT / ("runs/e594/%s_p0.json" % ("avr" if a.board == "avr" else a.board))
    rows = json.load(open(out)) if out.is_file() else []
    done = {r["id"] for r in rows}
    for i in ids:
        if i in done:
            continue
        info = L.build_layout(name, "C%03d" % i, a.setting, {r: tuple(v) for r, v in cs[i]["poses"].items()})
        pl = ROOT / info["dir"] / "placed.kicad_pcb"
        mv = moved(fpose, L.poses(pl.read_text())) if pl.is_file() and fpose else []
        rows.append({"id": i, "params": cs[i]["params"], "p0": info["p0"], "reasons": info["p0_reasons"],
                     "pin_exact": info.get("pin_exact"), "moved_vs_free": len(mv), "moved": mv[:12]})
        json.dump(rows, open(out, "w"), indent=1)
        print(i, info["p0"], len(mv), flush=True)


if __name__ == "__main__":
    main()
