"""E378 step 1: designer side-by-side mm in 2-wire adjacent pairs (outside any 3+ bundle), and how much v61 keeps."""
import glob, importlib.util, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
A = importlib.util.module_from_spec(sp)
sys.modules["autopsy"] = A
sp.loader.exec_module(A)

BOARDS = ["Aleste-520EX_aleste", "karabas-nano_karabas-nano-revB", "kitspace_PSLab", "P8000_WDC_Emulator_P8000_WDC_Emulator"]
out = {}
for b in BOARDS:
    full = "pcbench__" + b
    hits = sorted(glob.glob(str(ROOT / "runs/eval/fr-keepout@v61-e14-c1/*/" / full / "s*/routed.kicad_pcb")))
    hits = hits or sorted(glob.glob(str(ROOT / "runs/eval/fr-keepout@v61-e14-c1/*/" / full / "routed.kicad_pcb")))
    if not hits:
        out[b] = {"error": "no routed"}
        continue
    routed = Path(hits[0])
    inp = routed.parent / "input.kicad_pcb"
    if not inp.exists():
        inp = routed.parent.parent / "input.kicad_pcb"
    des = A._designer(ROOT, full)
    bi = A.parse_board(inp)
    seg = A.ratsnest(bi, max_pads=5000)
    f2 = A.find_bundles(bi, str(inp), seg, min_size=2)
    pairs = [x for x in f2 if x["wires"] == 2]
    big = [x for x in f2 if x["wires"] >= 3]
    ours = A.parse_board(routed)
    d = A.parse_board(des)
    ob, db = A._segs_by_net(ours), A._segs_by_net(d)
    rows = []
    dsum = osum = ksum = 0.0
    for p in pairs:
        n = p["nets"]
        if len(n) < 2:
            continue
        pp = min(p["pitch_a"], p["pitch_b"])
        dm = A._side_by_side(db.get(n[0]), db.get(n[1]), pitch=pp)
        om = A._side_by_side(ob.get(n[0]), ob.get(n[1]), pitch=pp)
        dsum += dm; osum += om; ksum += min(dm, om)
        rows.append({"a": p["a"], "b": p["b"], "nets": n, "order": p["order"], "designer_mm": round(dm, 1), "ours_mm": round(om, 1)})
    rows.sort(key=lambda r: -r["designer_mm"])
    out[b] = {"routed": str(routed), "pairs": len(pairs), "bundles3": len(big), "designer_mm": round(dsum, 1),
              "ours_mm": round(osum, 1), "kept_mm": round(ksum, 1), "lost_mm": round(dsum - ksum, 1), "top": rows[:15]}
    print(b, out[b]["pairs"], out[b]["designer_mm"], out[b]["ours_mm"], out[b]["lost_mm"])
tot = round(sum(v.get("lost_mm", 0) for v in out.values()), 1)
out["_total_lost_mm"] = tot
Path(ROOT / "runs/builder/e378").mkdir(parents=True, exist_ok=True)
(ROOT / "runs/builder/e378/pairs.json").write_text(json.dumps(out, indent=1))
print("total lost", tot)
