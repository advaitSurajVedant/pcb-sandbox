"""Compare footprint positions/rotations of two placed boards dirs; build the placement-v5 README table.
usage: python scripts/pv5_table.py ON_DIR  (writes runs/builder/placement-v5/README.md)"""
import json
import re
import sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
V4 = R / "runs/eval/placement-v4-place-v1-p1/place-v1"
FP = re.compile(r'\(footprint "[^"]*"(?:.*?)\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)(?:.*?)\(uuid "([^"]+)"\)', re.S)


def poss(path):
    txt = Path(path).read_text()
    out = {}
    for blk in re.split(r'\n\t\(footprint ', txt)[1:]:
        m = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', blk)
        u = re.search(r'\n\t\t\(uuid "([^"]+)"\)', blk)
        if m and u:
            out[u.group(1)] = (float(m.group(1)), float(m.group(2)), float(m.group(3) or 0) % 360)
    return out


def same(a, b):
    return a.keys() == b.keys() and all(abs(a[k][0] - b[k][0]) < 1e-4 and abs(a[k][1] - b[k][1]) < 1e-4 and
                                        abs(a[k][2] - b[k][2]) < 1e-4 for k in a)


def main():
    on = Path(sys.argv[1])
    rows = [json.loads(x) for x in (on / "rows.jsonl").read_text().splitlines() if x.strip()]
    res, ch = [], 0
    for r in rows:
        b = r["board"]
        a, c = poss(V4 / b / "placed.kicad_pcb"), poss(on / b / "placed.kicad_pcb")
        diff = not same(a, c)
        ch += diff
        s = r["summary"]
        res.append((b, bool(r.get("P0_ok")), r.get("edge_items_v4"), r.get("edge_items"), diff, s.get("edge_fallback"),
                    r["placer_s"], s.get("channel")))
    p0 = sum(x[1] for x in res)
    e4 = sum(x[2] or 0 for x in res)
    e5 = sum(x[3] or 0 for x in res)
    top = sorted(res, key=lambda x: -x[6])[:5]
    lines = [f"P0 {p0} of {len(res)}; edge items v4 {e4} -> v5 {e5}; placements changed {ch} of {len(res)}", "",
             "Builder, informational: placer + p1 P0 check + KiCad DRC on the placed board; no routing. "
             "Command: v4's plus --copper-edge, budget 300 s, CPUs 8-15 and 24-31, 4 boards at a time.", "",
             "5 longest placer wall seconds: " + ", ".join(f"{x[0][:24]} {x[6]}" for x in top), "",
             "| board | P0 | edge items v4 | edge items v5 | placement differs | parts placed without the clearance | placer s |",
             "|---|---|---|---|---|---|---|"]
    for x in sorted(res):
        lines.append(f"| {x[0]} | {'ok' if x[1] else 'FAIL'} | {x[2]} | {x[3]} | {'yes' if x[4] else 'no'} | {x[5]} | {x[6]} |")
    (R / "runs/builder/placement-v5/README.md").write_text("\n".join(lines) + "\n")
    print(lines[0])
    print(lines[4])
    print("fallback parts total:", sum((x[5] or 0) if isinstance(x[5], int) else 0 for x in res),
          "boards with fallback:", [x[0][:20] for x in res if x[5]])


main()
