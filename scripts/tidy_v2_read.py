"""pcb-mi9j: Referee-style median read of the straightened small boards (informational, builder numbers).
OFF = median of v37 e10 r1-r3 values; ON = straightened r1 board when kept (else the r1 board unchanged);
designer from runs/referee/pcb-932l/numbers.jsonl. M = median over the boards of (|OFF-des| - |ON-des|)
(m3, m5, m6 two-sided; m1, m4 one-sided max(0, x-des)). Boards: the small clean-in-all-3 ones."""
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, "scoreboard/tools")
from eval import structure  # noqa: E402
import tidy_numbers as tn  # noqa: E402
from router.tidy import straighten  # noqa: E402

V = Path(sys.argv[1] if len(sys.argv) > 1 else "runs/builder/tidy-small-v2")
RAW = json.loads((V / "part1_raw.json").read_text())
R = [Path(f"runs/eval/fr-keepout@v37-e10-r{i}/dev-v2-rs2") for i in (1, 2, 3)]
des = {}
for ln in Path("runs/referee/pcb-932l/numbers.jsonl").read_text().splitlines():
    r = json.loads(ln)
    if r["side"] == "designer":
        des[r["board"]] = r
KEYS = [("m5_side_by_side", "two"), ("m3_bends_per_10mm", "two"), ("m6_bundles", "two"), ("m4_axis", "one"), ("m1_vias_per_net", "one")]
ch = {k: [] for k, _ in KEYS}
closer = {k: 0 for k, _ in KEYS}
further = {k: 0 for k, _ in KEYS}
lost = 0
changed = 0
rows = []
for pb, st in sorted(RAW.items()):
    if pb not in des:
        continue
    d1 = R[0] / pb / "s0"
    c, _ = straighten.rules_of(d1 / "input.kicad_pcb", 0.0)
    c -= 0.02
    c = tn_c = c
    offs = [tn.numbers(structure.read_board(r / pb / "s0" / "routed.kicad_pcb"), c) for r in R]
    kept = st.get("kept")
    if kept is False:
        lost += 0  # reverted per board: the board stays as v37 made it
    onb = (V / pb / "straight.kicad_pcb") if kept else (d1 / "routed.kicad_pcb")
    changed += 1 if kept else 0
    on = tn.numbers(structure.read_board(onb), c)
    row = {"board": pb[8:30]}
    for k, side in KEYS:
        off = statistics.median(o[k] for o in offs)
        dd = des[pb].get(k)
        if dd is None or off is None or on[k] is None:
            continue
        f = (lambda x: max(0.0, x - dd)) if side == "one" else (lambda x: abs(x - dd))
        v = f(off) - f(on[k])
        ch[k].append(v)
        if v > 0.001:
            closer[k] += 1
        elif v < -0.001:
            further[k] += 1
        row[k] = round(v, 3)
    rows.append(row)
L = [f"boards read {len(rows)}; changed and kept {changed}; reverted for DRC {sum(1 for s in RAW.values() if s.get('kept') is False)}; lost 0 (a failing board keeps v37's route)"]
for k, side in KEYS:
    M = statistics.median(ch[k]) if ch[k] else None
    L.append(f"{k} ({side}): M={M if M is None else round(M, 4)} closer {closer[k]} | further {further[k]}")
(V / "median_read.md").write_text("\n".join(L) + "\n")
(V / "median_rows.json").write_text(json.dumps(rows))
print("\n".join(L))
