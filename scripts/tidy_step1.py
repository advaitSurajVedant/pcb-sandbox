"""tidy-small PART 1 driver (pcb-7rus): metrics of ours (v34 e10 r1) vs the designers on the small dev-v2 boards."""
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, ".")
from eval import layout, structure  # noqa: E402
from router.tidy.metrics import metrics  # noqa: E402

OUT = Path("runs/builder/pcb-7rus").resolve()
RUN = Path("runs/eval/fr-keepout@v34-e10-r1/dev-v2-rs2")
KEYS = ["m1_vias", "m1_vias_per_net", "m2_detour", "m3_bends_per_10mm", "m4_axis", "m5_side_by_side", "m6_bundles",
        "m7_one_layer"]
HIGHER_BETTER = {"m4_axis", "m5_side_by_side", "m6_bundles", "m7_one_layer"}


def main():
    boards = sorted(p.name for p in RUN.iterdir() if p.is_dir() and p.name.startswith("pcbench__"))
    pairs = []
    for b in boards:
        raw = Path("runs/fixtures") / b[len("pcbench__"):] / "raw.kicad_pcb"
        pairs.append((raw, OUT / "designer" / f"{b}.kicad_pcb"))
    structure.resave_all(pairs)
    rows = []
    for b, (_, dst) in zip(boards, pairs):
        d = RUN / b / "s0"
        ours = structure.read_board(d / "routed.kicad_pcb")
        if len(ours["pad_list"]) > 120:
            continue
        c = layout.c_of(json.loads((d / "input.rules.json").read_text())) if (d / "input.rules.json").is_file() else 0.2
        des = structure.read_board(dst)
        for side, bd in (("ours", ours), ("designer", des)):
            rows.append({"board": b, "side": side, "pads": len(ours["pad_list"]), "c": c, **metrics(bd, c)})
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "metrics.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    by = {}
    for r in rows:
        by.setdefault(r["board"], {})[r["side"]] = r
    lines = []
    for k in KEYS:
        rat, worse = [], 0
        for b, s in by.items():
            o, d = s["ours"][k], s["designer"][k]
            if o is None or d is None:
                continue
            if k in HIGHER_BETTER:
                bad = o < 0.75 * d
            else:
                bad = o > 1.25 * d
            worse += bad
            if d:
                rat.append(o / d)
        lines.append((worse, k, statistics.median([s["ours"][k] for s in by.values() if s["ours"][k] is not None]),
                      statistics.median([s["designer"][k] for s in by.values() if s["designer"][k] is not None]),
                      statistics.median(rat) if rat else None))
    lines.sort(reverse=True)
    md = [f"# tidy-small step 1 (informational): ours = v34 e10 r1, {len(by)} small boards (<=120 pads)",
          "Per number: median ours | median designer | median of ours/designer | boards where ours is >=25% worse",
          "(vias, detour, bends: higher is worse; axis, side-by-side, bundles, one-layer: lower is worse)"]
    for w, k, mo, md_, mr in lines:
        md.append(f"- {k}: {mo:.3f} | {md_:.3f} | {mr if mr is None else round(mr, 2)} | {w} of {len(by)}")
    (OUT / "step1.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    sc = sorted(by, key=lambda b: -(by[b]["ours"]["m1_vias"] / max(1, by[b]["designer"]["m1_vias"])
                                    + by[b]["ours"]["m3_bends_per_10mm"] / max(0.01, by[b]["designer"]["m3_bends_per_10mm"])))
    print("worst", sc[:3])


main()
