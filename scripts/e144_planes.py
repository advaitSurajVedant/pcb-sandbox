"""E144 step 2(3): our signal wire on the designer's plane layers, matched by stack position, not name, on Router v40's
dev-v2 runs (runs/eval/fr-keepout@v40-e13-c1) for every board whose designer file has 4+ copper layers.
-> runs/builder/e144/planes.json"""
import json, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e144_bundles as B
A = B.A
root = Path(".")
run = root / "runs/eval/fr-keepout@v40-e13-c1/dev-v2-rs2"


def planes_idx(d):
    old = A._planes(d)
    return {d["layers"].index(n): v for n, v in old.items()}


def sig_mm(b, planes_i):
    tot = 0.0
    for t in b["tracks"]:
        if t[5] in planes_i and b["nets"][t[6]] not in planes_i[t[5]]:
            tot += math.hypot(t[2] - t[0], t[3] - t[1])
    return round(tot, 1)


out = []
for bd in sorted(run.iterdir()):
    rt = bd / "s0" / "routed.kicad_pcb"
    dp = A_ = None
    name = bd.name
    dp = A._designer(root, name) if hasattr(A, "_designer") else None
    if not rt.exists() or not dp:
        continue
    try:
        d = A.parse_board(dp)
        if len(d["layers"]) < 4:
            continue
        b = A.parse_board(rt)
        pi = planes_idx(d)
        old_planes = A._planes(d)
        out.append({"board": name, "layers_designer": d["layers"], "layers_ours": b["layers"],
                    "plane_layers_designer": [d["layers"][i] for i in pi],
                    "old_by_name": A._signal_mm(b, old_planes) if old_planes else None,
                    "by_position": {"ours": sig_mm(b, pi), "designer": sig_mm(d, pi)} if pi else None})
    except Exception as e:   # noqa
        out.append({"board": name, "error": str(e)[:80]})
Path("runs/builder/e144/planes.json").write_text(json.dumps(out, indent=1))
ok = [r for r in out if r.get("by_position")]
mis = [r for r in ok if r["old_by_name"] != r["by_position"]["ours"]]
print(json.dumps({"boards_4plus_layers": len(out), "with_planes": len(ok), "name_vs_position_differ": len(mis),
                  "ours_mm_on_planes": round(sum(r["by_position"]["ours"] for r in ok), 1),
                  "designer_mm_on_planes": round(sum(r["by_position"]["designer"] for r in ok), 1),
                  "old_reading_mm": round(sum(r["old_by_name"] or 0 for r in ok), 1)}))
for r in mis[:6]:
    print(r["board"][:50], r["layers_designer"], r["layers_ours"], r["old_by_name"], r["by_position"])
