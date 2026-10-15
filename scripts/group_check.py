"""pcb-fpxu step 1: groups vs the designer's side-by-side pairs (informational).
Run with system python3 (pcbnew): python3 scripts/group_check.py [--limit N]
Per board: how many of the designer's net pairs (router/learn labels) sit in one of our groups (same net pair
both present in one group), plus group counts and the coarse-grid size. Prints one JSON summary."""
import json
import sys
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.fr_keepout import groups, coarse_grid, plan_input  # noqa: E402
from router.learn.label_boards import fixture_path  # noqa: E402


def main():
    lim = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 10**9
    rows, tp, tf = [], 0, 0
    lab_dir = ROOT / "runs/builder/pcb-eun4/dev-v2"
    only = None
    if "--boards" in sys.argv:
        only = set(Path(sys.argv[sys.argv.index("--boards") + 1]).read_text().split())
    for lf in sorted(lab_dir.glob("*.json")):
        if only is not None and lf.stem not in only:
            continue
        lab = json.loads(lf.read_text())
        if not lab["groups"]:
            continue
        if len(rows) >= lim:
            break
        p = fixture_path(lab["board"])
        if p is None:
            continue
        d = plan_input.load(p, plan_input.required_path(lab["board"]) if "--required" in sys.argv else None)
        pitch = d["width"] + d["clearance"]
        reach = float(sys.argv[sys.argv.index("--reach") + 1]) if "--reach" in sys.argv else 4.0
        gs = groups.find_groups(d["conns"], pitch, reach_pitches=reach,
                               strict="--strict" in sys.argv)
        ours = set()
        for g in gs:
            for a, b in combinations(g["nets"], 2):
                ours.add((a, b))
        want = set()
        for g in lab["groups"]:
            for a, b in combinations(sorted(g["nets"]), 2):
                want.add((a, b))
        hit = len(want & ours)
        tp += hit
        tf += len(want)
        grid = coarse_grid.CoarseGrid(d["bbox"], 4 * pitch, pitch, ["F.Cu", "B.Cu"])
        grid.add_board(d, ["F.Cu", "B.Cu"])
        rows.append({"board": lab["board"], "pairs": len(want), "hit": hit, "ours_groups": len(gs),
                     "ours_pairs": len(ours), "grid": [grid.nx, grid.ny]})
    out = ROOT / "runs/builder/pcb-fpxu"
    if "--out" in sys.argv:
        out = Path(sys.argv[sys.argv.index("--out") + 1])
    out.mkdir(parents=True, exist_ok=True)
    (out / (sys.argv[sys.argv.index("--name") + 1] if "--name" in sys.argv else "group_check.json")).write_text(json.dumps(rows, indent=1))
    print(json.dumps({"boards": len(rows), "designer_pairs": tf, "contained": tp,
                      "share": round(tp / max(1, tf), 3),
                      "ours_pairs": sum(r["ours_pairs"] for r in rows)}))


if __name__ == "__main__":
    main()
