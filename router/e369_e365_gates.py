"""Gate reader for the E365 step 3 / E369 step 4 job. Informational. Usage: uv run python router/e369_e365_gates.py"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def rows(p):
    p = ROOT / p
    if not p.exists():
        return []
    out = []
    for l in p.read_text().splitlines():
        try:
            out.append(json.loads(l))
        except Exception:
            pass
    return out


def main():
    r2 = rows("runs/builder/e365/s2/rows.jsonl")
    r4 = rows("runs/builder/e369/s4/rows.jsonl")
    print(f"E365 rows {len(r2)}/6, E369 rows {len(r4)}/34")
    by = {}
    for r in r2:
        by.setdefault(r["board"], {})[r["arm"]] = r
    for b, arms in sorted(by.items()):
        s = " ".join(f"{a}:{x.get('opens','?')}op/{x.get('kept_mm','?')}mm/{x.get('status')}" for a, x in sorted(arms.items()))
        d, bt = arms.get("default"), arms.get("best")
        g = "wait"
        if d and bt and d.get("opens") is not None and bt.get("opens") is not None:
            g = "PASS" if bt["opens"] <= d["opens"] else "FAIL"
        print(f"E365 {b}: {s} gate={g}")
    ok = [r for r in r4 if r.get("pick_kept_mm") is not None and r.get("v0_kept_mm") is not None and r.get("designer_mm")]
    errs = [r["board"] for r in r4 if r not in ok]
    if ok:
        dm = sum(r["designer_mm"] for r in ok)
        v0, pk = sum(r["v0_kept_mm"] for r in ok) / dm, sum(r["pick_kept_mm"] for r in ok) / dm
        sl = sum(r.get("sum_lay_s") or 0 for r in ok)
        s0 = sum(r.get("v0_s") or 0 for r in ok)
        print(f"E369 n={len(ok)} V0 share {v0:.3f} pick share {pk:.3f} diff {pk - v0:+.3f} (gate >= +.02: {'PASS' if pk - v0 >= .02 else 'no'})")
        print(f"E369 lay s sum {sl:.0f} vs V0 {s0:.0f} ratio {sl / s0 if s0 else float('nan'):.2f} (gate <= 4)")
        # parallel lay: wall per board = max(var_secs); gate wall <= 2x V0 s per board, Aleste wall <= 1500 s
        w = [(r, max(r["var_secs"])) for r in ok if r.get("var_secs")]
        bad = [r["board"][:20] for r, t in w if r.get("v0_s") and t > 2 * r["v0_s"]]
        print(f"E369 wall=max(var_secs): sum {sum(t for _, t in w):.0f} s; boards over 2x V0: {len(bad)} {bad[:4]}")
        for r, t in w:
            if "aleste" in r["board"].lower():
                print(f"E369 Aleste wall {t:.0f} s (gate <= 1500: {'PASS' if t <= 1500 else 'no'})")
        s4 = [r for r in ok if r.get("own_sbs") and len(r["own_sbs"]) >= 4 and all(x is not None for x in r["own_sbs"][:4])]
        if s4:
            b4 = sum(max(r["own_sbs"][:4]) for r in s4); b8 = sum(max(x for x in r["own_sbs"] if x is not None) for r in s4)
            d0 = sum(r["own_sbs"][0] for r in s4); dm4 = sum(r["designer_mm"] for r in s4)
            print(f"E369 own-sbs share n={len(s4)}: default {d0 / dm4:.3f} best-of-4 {b4 / dm4:.3f} best-of-8 {b8 / dm4:.3f}")
        al = [r for r in ok if "aleste" in r["board"].lower()]
        for r in al:
            print(f"E369 {r['board']} lay {r.get('sum_lay_s')} s (gate <= 900)")
    print("E369 boards with errors/missing:", errs[:10], [r.get("s4_err") or r.get("status") for r in r4 if r["board"] in errs][:5])


main()
