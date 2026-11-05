"""E369 local: per board, default lay twice (R0, and variant 0 inside best-of-4) and best-of-4 (B4, PCB_PLAN_BEST_OF=4 PCB_PLAN_KEEP=1).
3 procs. Out runs/builder/e369/ (rows.jsonl, local3.md). usage: e369_local3.py [boards,..] [--md-only]"""
import sys, json, os
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router import e360_lay  # noqa: F401
from router import e338_lay_search as m
from router import e335_lay_search as e5
from router.fr_keepout.lay_both import laid_mm
from multiprocessing import Pool
OUT = ROOT / "runs/builder/e369"
BOARDS = ["Teensy-3.5-Breakout-Boaard_Teensy_35_Breakout_v1", "kitspace_d20_tri_r0.2", "headstage-adapter_headstage_adapter"]
m.ARMS["R0"] = dict(m.ARMS["SW1T"])
m.ARMS["B4"] = dict(m.ARMS["SW1T"], PCB_PLAN_BEST_OF="4", PCB_PLAN_KEEP="1")
m.OUT = OUT / "work_root"


def job(j):
    n, arm = j
    m.OUT = OUT / "work_root"
    r = m.one((n, arm, 900))
    if arm == "B4" and r.get("status") == "ok":
        a = e5.ap(); src, inp = e5.board_paths(n)
        des = a._designer(ROOT, "pcbench__" + n) or a._designer(ROOT, n)
        wd = m.OUT / "work" / n / arm
        v = []
        for k in range(4):
            f = wd / ("lay.kicad_pcb.v%d" % k)
            try:
                lm = laid_mm(json.loads((wd / ("lay.kicad_pcb.v%d.json" % k)).read_text()))
                v.append(dict(laid=round(lm, 1), kept=a.bundles_only(str(wd / "input.kicad_pcb"), str(f), str(des))["ours_mm"]))
            except Exception as e:
                v.append(dict(err=str(e)[:60]))
        r["variants"] = v
        try:
            r["plan_pick"] = json.loads((wd / "lay.json").read_text().strip().splitlines()[-1]).get("plan_pick")
        except Exception:
            pass
    return r


def md():
    rows = [json.loads(l) for l in open(OUT / "rows.jsonl")]
    L = ["# E369 step 1 local (informational): best-of-4 plan pick vs default, kept side-by-side mm", ""]
    ok = 0
    for n in BOARDS:
        R = {r["arm"]: r for r in rows if r["board"] == n}
        b = R.get("B4", {}); v = b.get("variants", [])
        r0 = R.get("R0", {}).get("kept_mm"); b0 = v[0].get("kept") if v else None
        pk = (b.get("plan_pick") or {}).get("pick")
        L.append("## %s\n- default run A (alone): %s mm; default run B (variant 0 in best-of-4): %s mm" % (n, r0, b0))
        L.append("- variants kept mm: %s; laid mm: %s" % ([x.get("kept") for x in v], [x.get("laid") for x in v]))
        L.append("- picked (most laid mm) variant %s: kept %s mm; oracle best kept %s" % (pk, b.get("kept_mm"), max([x.get("kept", 0) for x in v] or [0])))
        L.append("- seconds: B4 total %s, R0 %s; per variant %s" % (b.get("secs"), R.get("R0", {}).get("secs"), (b.get("plan_pick") or {}).get("secs")))
        if b.get("kept_mm") is not None and r0 and b0:
            base = max(r0, b0)
            L.append("- repeatability: default A vs B differ by %.1f%%; picked vs better default %+.1f%%" % (100 * abs(r0 - b0) / base, 100 * (b["kept_mm"] / base - 1)))
            ok += b["kept_mm"] >= 1.05 * base
    L.append("\nGate (best-of-4 >= default +5%% on 2 of 3, never below default): %d of 3 boards >= +5%%" % ok)
    (OUT / "local3.md").write_text("\n".join(L) + "\n"); print("\n".join(L[-14:]))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); m.OUT.mkdir(parents=True, exist_ok=True)
    if "--md-only" in sys.argv:
        md(); sys.exit()
    bs = [a for a in sys.argv[1:] if not a.startswith("-")]
    bs = bs[0].split(",") if bs else BOARDS
    jobs = [(b, a) for a in ("B4", "R0") for b in bs]
    os.environ.update(E364_POPSCALE="8000")
    with Pool(3) as pl, open(OUT / "rows.jsonl", "a") as f:
        for r in pl.imap_unordered(job, jobs):
            f.write(json.dumps(r) + "\n"); f.flush()
    md()
