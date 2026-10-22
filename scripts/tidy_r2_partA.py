"""pcb-48oi part A (m1 one-sided) (informational): via pass ON vs v37 OFF (median of 3 e10 runs) vs designer, m1..m7, small boards."""
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, ".")
from eval import layout, structure  # noqa: E402
from router.tidy.metrics import metrics as tm  # noqa: E402

V = Path("runs/builder/tidy-small-v1")
R = [Path(f"runs/eval/fr-keepout@v37-e10-r{i}/dev-v2-rs2") for i in (1, 2, 3)]
K = ["m1_vias", "m2_detour", "m3_bends_per_10mm", "m4_axis", "m5_side_by_side", "m6_bundles", "m7_one_layer"]
des = {}
for ln in Path("runs/builder/pcb-7rus/metrics.jsonl").read_text().splitlines():
    r = json.loads(ln)
    if r["side"] == "designer":
        des[r["board"]] = r
cnt = {k: [0, 0] for k in K}
nacted = 0
for pb, d in sorted(des.items()):
    b = pb[len("pcbench__"):]
    on = None
    for s in ("step7", "step4"):
        f = V / s / "on" / b / "routed.kicad_pcb"
        if f.is_file():
            on = f
            break
    if on is None:
        continue
    nacted += 1
    rj = R[0] / pb / "s0" / "input.rules.json"
    c = layout.c_of(json.loads(rj.read_text())) if rj.is_file() else 0.2
    offs = [tm(structure.read_board(r / pb / "s0" / "routed.kicad_pcb"), c) for r in R
            if (r / pb / "s0" / "routed.kicad_pcb").is_file()]
    onm = tm(structure.read_board(on), c)
    for k in K:
        vals = [o[k] for o in offs if o[k] is not None]
        if not vals or onm[k] is None or d[k] is None:
            continue
        off = statistics.median(vals)
        if k == "m1_vias":
            a, n = max(0, off - d[k]), max(0, onm[k] - d[k])
            if a == 0 and n == 0:
                continue
            if n == 0 or n <= 0.9 * a:
                cnt[k][0] += 1
            elif n >= 1.1 * a:
                cnt[k][1] += 1
            continue
        a, n = abs(off - d[k]), abs(onm[k] - d[k])
        eps = 0.02 * max(abs(d[k]), 0.05)
        if n <= 0.9 * a and a - n > eps:
            cnt[k][0] += 1
        elif n >= 1.1 * a and n - a > eps:
            cnt[k][1] += 1
L = ["# tidy-small-r2 part 1 (informational, builder numbers)",
     f"ON = via-pass stored routes (step7 else step4), {nacted} small boards with a stored ON route; boards with none = v37 code, not counted. OFF = median of v37 e10 r1-r3; designer = pcb-7rus.",
     "closer/further = |ON-designer| <=0.9x / >=1.1x |OFF-designer| (and > 2% of designer value). boards: closer | further"]
for k in K:
    L.append(f"- {k}: {cnt[k][0]} | {cnt[k][1]}")
ok = [k for k in ("m1_vias", "m3_bends_per_10mm", "m5_side_by_side", "m6_bundles") if cnt[k][0] > cnt[k][1]]
nw = [k for k in K if cnt[k][1] > cnt[k][0]]
L.append(f"closer on more boards than further: {ok}; further on more boards: {nw}")
Path("runs/builder/tidy-small-r2").mkdir(parents=True, exist_ok=True)
Path("runs/builder/tidy-small-r2/partA_raw.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
