"""E344 step 6: per-board kept mm / coverage per arm from runs/builder/e344/lay/rows.jsonl -> use.txt; sign tests."""
import json, math
from pathlib import Path
R = Path(__file__).resolve().parents[1]; O = R / "runs/builder/e344"
rows = {}
for l in open(O / "lay/rows.jsonl"):
    r = json.loads(l)
    if r.get("status") == "ok" and r["arm"].startswith("P"):
        r["kept_mm"] = r.get("kept_mm") or 0.0; r["coverage"] = r.get("coverage") or 0.0
        rows[(r["board"], r["arm"])] = r
arms = ["Psearch", "Pdesigner", "Prule", "Pexitrule", "Pmribbon", "Pmexit"]
bs = sorted({b for b, a in rows if all((b, x) in rows for x in arms)})
out = [f"boards with all arms: {len(bs)}", "board  " + "  ".join(f"{a}(mm/cov)" for a in arms)]
for b in bs:
    out.append(b[:34] + "  " + "  ".join(f"{rows[(b,a)]['kept_mm']:.0f}/{rows[(b,a)]['coverage']:.2f}" for a in arms))
def sign(a, b):
    w = sum(rows[(x, a)]["kept_mm"] > rows[(x, b)]["kept_mm"] for x in bs); l = sum(rows[(x, a)]["kept_mm"] < rows[(x, b)]["kept_mm"] for x in bs)
    n = w + l; p = sum(math.comb(n, k) for k in range(max(w, l), n + 1)) * 2 / 2 ** n if n else 1
    return w, l, min(p, 1.0)
out.append("mean kept mm / coverage: " + "; ".join(f"{a} {sum(rows[(b,a)]['kept_mm'] for b in bs)/len(bs):.1f}/{sum(rows[(b,a)]['coverage'] for b in bs)/len(bs):.3f}" for a in arms))
for a in ("Pmribbon", "Pmexit"):
    for ref in ("Psearch", "Prule", "Pdesigner"):
        w, l, p = sign(a, ref)
        cd = sum(rows[(b, a)]["coverage"] - rows[(b, ref)]["coverage"] for b in bs) / len(bs)
        out.append(f"{a} vs {ref}: wins {w} losses {l} sign p={p:.3f}; mean coverage diff {cd:+.3f}")
out.append("clearance errors (clr_errs) on Aleste/karabas/Control/srambo: " + "; ".join(f"{b[:20]}:{a}={rows[(b,a)].get('clr_errs')}" for b in bs if any(k in b for k in ("Aleste", "karabas", "Control_20", "srambo_1")) for a in arms))
(O / "use.txt").write_text("\n".join(out) + "\n"); print("\n".join(out[-9:]))
