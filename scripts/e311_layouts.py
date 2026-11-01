"""E311 step 1: 8 diverse legal layouts per big board (reuses joint-search-v9's 16-setting pool on disk).
Includes the wire-length pick (min HPWL) and v9's pick (the pool member equal to its output placement).
The other 6: farthest-first in z-scored E297 features. Output: runs/builder/e311/layouts/<board>/<k>/placed.*,
runs/builder/e311/layouts.json. P0 is re-checked on every kept layout (0 courtyard/pad/edge errors, no copper added)."""
import hashlib
import json
import shutil
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
from router.e292_launch import VARIANTS, proxies  # noqa: E402
from router.search import learned_pick as lp, place_search as ps  # noqa: E402

R = ROOT / "runs/eval/joint-search-v9-place-v2-rs2-e14-pin40-r1/place-v2-rs2"
OUT = ROOT / "runs/builder/e311"
B = ["bobc_matrix_clock", "newer-motor-controllers_stm32f407riser", "kitspace_120-channel-test-board",
     "TMC261-stepstick_TMC261-stepstick-v1.1", "OpenHardwareExG_Shield_OpenHardwareExG_Shield"]
SIDE = (".kicad_pro", ".kicad_dru", ".designer.json", ".required.json", ".layout.json")
K = 8


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    rows = {}
    for l in open(R / "rows.jsonl"):
        r = json.loads(l)
        rows[r["board"]] = r
    summary = {}
    for b in B:
        pd = R / b / "place"
        inp, fixed, wd = pd / "input.kicad_pcb", pd / "fixed.json", pd / "placed.lp-work"
        v9sha = sha(pd / "placed.kicad_pcb")
        pool, seen = [], {}
        for i in range(len(VARIANTS)):
            p = wd / str(i) / "placed.kicad_pcb"
            if not p.is_file() or sha(p) in seen or not ps.p0_ok(inp, p, fixed):
                continue
            seen[sha(p)] = i
            f = lp.features(p)
            pool.append({"i": i, "variant": VARIANTS[i][0], "p": p, "f": f, "hpwl": proxies(p)["hpwl_mm"],
                         "v9": sha(p) == v9sha})
        if len(pool) < K:  # the 16 settings give fewer than 8 distinct legal layouts: more placer settings
            base = ["--channel", "1", "--spread", "2"]
            extra = [("ch0.5", ["--channel", "0.5", "--spread", "2"]), ("ch2", ["--channel", "2", "--spread", "2"]),
                     ("spread1", ["--channel", "1", "--spread", "1"]), ("halo0.6", base + ["--halo", "0.6"]),
                     ("sweeps5", base + ["--sweeps", "5"]), ("icm3", base + ["--ic-margin", "3"]),
                     ("pair4", base + ["--pair-w", "4"]), ("edge3", base + ["--edge-band", "3"])]
            from concurrent.futures import ThreadPoolExecutor
            xd = OUT / "extra" / b
            with ThreadPoolExecutor(max_workers=8) as ex:
                got = list(ex.map(lambda t: lp._place_one(inp, fixed, xd / t[0], t[0], t[1], 120.0), extra))
            for (nm, _), p in zip(extra, got):
                if p is None or sha(p) in seen or not ps.p0_ok(inp, p, fixed):
                    continue
                seen[sha(p)] = nm
                pool.append({"i": nm, "variant": nm, "p": p, "f": lp.features(p), "hpwl": proxies(p)["hpwl_mm"],
                             "v9": False})
        X = np.array([e["f"] for e in pool], float)
        s = X.std(0)
        s[s == 0] = 1
        Z = (X - X.mean(0)) / s
        chosen = [min(range(len(pool)), key=lambda j: pool[j]["hpwl"])]
        v9 = [j for j, e in enumerate(pool) if e["v9"]]
        if v9 and v9[0] not in chosen:
            chosen.append(v9[0])
        while len(chosen) < min(K, len(pool)):
            d = [min(np.linalg.norm(Z[j] - Z[c]) for c in chosen) if j not in chosen else -1 for j in range(len(pool))]
            chosen.append(max(range(len(pool)), key=lambda j: d[j]))
        out = []
        for k, j in enumerate(chosen):
            e = pool[j]
            d = OUT / "layouts" / b / str(k)
            d.mkdir(parents=True, exist_ok=True)
            shutil.copy(e["p"], d / "placed.kicad_pcb")
            for ext in SIDE:
                for src in (e["p"].with_suffix(ext), pd / ("input" + ext)):
                    if src.exists():
                        shutil.copy(src, d / ("placed" + ext))
                        break
            shutil.copy(pd / "input.kicad_pcb", d / "input.kicad_pcb")
            shutil.copy(fixed, d / "fixed.json")
            for ext in SIDE:
                if (pd / ("input" + ext)).exists():
                    shutil.copy(pd / ("input" + ext), d / ("input" + ext))
            ok = ps.p0_ok(d / "input.kicad_pcb", d / "placed.kicad_pcb", d / "fixed.json")
            out.append({"k": k, "pool_i": e["i"], "variant": e["variant"], "hpwl": e["hpwl"], "v9_pick": e["v9"],
                        "wl_pick": j == chosen[0], "P0": bool(ok), "route_budget_s": rows[b]["budget_s"]["route_s"]})
        summary[b] = {"pool_legal_distinct": len(pool), "layouts": out}
        print(b[:24], len(pool), [(o["variant"], o["P0"]) for o in out])
    (OUT / "layouts.json").write_text(json.dumps(summary, indent=1))
    n = sum(len(v["layouts"]) for v in summary.values())
    print(json.dumps({"layouts": n, "P0_ok": sum(o["P0"] for v in summary.values() for o in v["layouts"])}))


if __name__ == "__main__":
    main()
