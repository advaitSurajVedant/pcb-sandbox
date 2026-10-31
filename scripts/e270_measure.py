"""E270 s1 measure: kept side-by-side mm (e266 rule, n1 of each adjacent pair) on v40 / ALONE / designer, + E268 classes on ALONE.
Informational. usage: python3 scripts/e270_measure.py  (run with uv run python)"""
import json, shutil, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e266_split as S
import e268_parts as P
import e256_lib
ROOT, ap = S.ROOT, S.ap
E = ROOT / "runs/builder/e270"
V40 = S.RUN
names = [p.name for p in E.iterdir() if (p / "s0/routed.kicad_pcb").exists()]
dres = {}


def with_run(root, fn, name):
    S.RUN = root; P.RUN = root
    return fn(name)


res = {}
for n in sorted(names):
    v = with_run(V40, S.run, n)
    a = with_run(E, S.run, n)
    # designer: fake dir
    dd = E / "designer" / n / "s0"; dd.mkdir(parents=True, exist_ok=True)
    shutil.copy(E / n / "s0/input.kicad_pcb", dd / "input.kicad_pcb")
    shutil.copy(e256_lib.norm_path(ap._designer(ROOT, n)), dd / "routed.kicad_pcb")
    g = with_run(E / "designer", S.run, n)
    cl = with_run(E, P.run, n)
    ai = ap.parse_board(E / n / "s0/alone_in.kicad_pcb")
    inp = ap.parse_board(E / n / "s0/input.kicad_pcb")
    bundles = ap.find_bundles(inp, str(E / n / "s0/input.kicad_pcb"), ap.ratsnest(inp, max_pads=5000))
    bnets = {x for b in bundles for x in b["nets"]}
    b = ap.parse_board(E / n / "s0/routed.kicad_pcb")
    op_a = len({b["nets"][o[4]] for o in ap.ratsnest(b, max_pads=5000)} & bnets)
    bv = ap.parse_board(V40 / n / "s0/routed.kicad_pcb")
    op_v = len({bv["nets"][o[4]] for o in ap.ratsnest(bv, max_pads=5000)} & bnets)
    res[n] = dict(bundle_nets=len(bnets), designer=g["kept"], v40=v["kept"], alone=a["kept"], open_v40=op_v, open_alone=op_a,
                  v40_div=v["div"], alone_cls=cl["cls"], alone_div=cl["div"])
out = ["# E270 s1 (informational): kept side-by-side mm per board (designer / v40 / ALONE), bundle nets left open (v40 / ALONE)"]
T = defaultdict(float)
for n, r in res.items():
    out.append(f"- {n}: nets {r['bundle_nets']}, designer {r['designer']:.0f}, v40 {r['v40']:.0f}, ALONE {r['alone']:.0f}, ratio {r['alone']/max(r['v40'],1):.2f}, open nets {r['open_v40']}/{r['open_alone']}, diverged v40 {r['v40_div']:.0f} ALONE {r['alone_div']:.0f} {({k: round(x) for k, x in r['alone_cls'].items()})}")
    for k in ("designer", "v40", "alone", "v40_div", "alone_div"):
        T[k] += r[k]
out.append(f"TOTAL designer {T['designer']:.0f} mm (denominator), v40 {T['v40']:.0f}, ALONE {T['alone']:.0f}, ratio ALONE/v40 {T['alone']/max(T['v40'],1):.2f}; diverged v40 {T['v40_div']:.0f} ALONE {T['alone_div']:.0f}")
(E / "s1.md").write_text("\n".join(out) + "\n")
(E / "raw.json").write_text(json.dumps(res, indent=1, default=str))
print("\n".join(out))
