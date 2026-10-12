#!/usr/bin/env python3
"""Per-board size and density features of the four suites -> data/features/<suite>.json (pcb-vjg4).

Measured on the board as the suite gives it to the router/placer (input.kicad_pcb), by parsing with
tools/board_summary.py's reader. No routing, no scoring. Deterministic: two runs give identical files.
usage: board_features.py [suite ...]    (default: dev-v2 dev-v1 place-v1 place-v2)
"""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import board_summary as bs  # noqa: E402

# suite name -> (eval/suites file, folder holding <id>/input.kicad_pcb)
SUITES = {
    "dev-v2": ("dev-v2", "runs/suites/dev-v2"),
    "dev-v1": ("dev", "runs/suites/dev"),
    "place-v1": ("place-v1", "data/boards/placement"),
    "place-v2": ("place-v2", "data/boards/placement"),
}
# stored Referee runs whose rows carry tiers.detail.required (the scorer's own connection count)
SCORED_RUNS = {
    "dev-v2": ["runs/eval/fr-keepout@v21-e7-c1/dev-v2/summary.json", "runs/eval/fr-keepout@v22-e7-c1/dev-v2/summary.json"],
    "dev-v1": ["runs/eval/fr-keepout@v21-e7-c1/dev/summary.json", "runs/eval/fr-keepout@v22-e7-c1/dev/summary.json"],
    "place-v1": ["runs/eval/placement-v4-place-v1-p1-e7/place-v1/rows.jsonl",
                 "runs/eval/grid-place-v1-p1-aa1-e7/place-v1/rows.jsonl"],
    "place-v2": ["runs/eval/placement-v4-place-v2-e7-r1/place-v2/rows.jsonl",
                 "runs/eval/grid-place-v2-e7-aa1/place-v2/rows.jsonl"],
}
HEADER = {
    "units": "mm for lengths, cm2 for areas",
    "connections": "sum over routable nets (nets with >= 2 non-NPTH pads) of (pads on the net - 1)",
    "components": "footprints with at least one pad on a routable net",
    "pads": "pads (not NPTH) on routable nets",
    "copper_layers": "number of *.Cu layers declared by the board",
    "area_cm2": "area of the Edge.Cuts bounding box (bounding box, not the outline polygon)",
    "components_per_cm2": "components / area_cm2",
    "pads_per_cm2": "pads / area_cm2",
    "connections_per_cm2_per_layer": "connections / (area_cm2 * copper_layers)",
    "human_track_mm_per_cm2_per_layer": "track length (segments and arcs) of the suite's human-routed reference board "
                                        "/ (area_cm2 * copper_layers); null where the suite holds none",
    "connections_scored": "the Referee's own count of required connections (tiers.detail.required) from the stored "
                          "run files in scored_from, where a row carries one, else null",
}


def features(pcb: Path):
    root = bs.parse(pcb.read_text(encoding="utf-8", errors="replace"))
    s = bs.summarize(pcb)
    names = {}
    for n in bs.kids(root, "net"):
        if len(n) >= 3:
            names[str(n[1])] = str(n[2])

    def net_of(node):  # same rule as board_summary.summarize
        n = bs.kid(node, "net")
        if n is None or len(n) < 2:
            c = bs.kid(node, "net_name")
            return str(c[1]) if c and len(c) > 1 and c[1] else None
        if len(n) >= 3:
            return str(n[2]) or None
        if isinstance(n[1], bs.Q):
            return str(n[1]) or None
        return names.get(str(n[1]), f"#{n[1]}") or None

    per_net, fp_nets = Counter(), []
    for fp in bs.kids(root, "footprint") + bs.kids(root, "module"):
        mine = []
        for pad in bs.kids(fp, "pad"):
            ptype = str(pad[2]) if len(pad) > 2 else "?"
            net = net_of(pad)
            if net and ptype != "np_thru_hole":
                per_net[net] += 1
                mine.append(net)
        fp_nets.append(mine)
    routable = {n for n, c in per_net.items() if c >= 2}
    comps = sum(1 for m in fp_nets if any(n in routable for n in m))
    pads = sum(per_net[n] for n in routable)
    conns = sum(per_net[n] - 1 for n in routable)
    o = s["outline"]
    area = round(o["w_mm"] * o["h_mm"] / 100.0, 3) if o else None
    layers = len(s["copper_layers"])
    out = {"connections": conns, "components": comps, "pads": pads, "copper_layers": layers,
           "area_cm2": area, "outline_w_mm": o and o["w_mm"], "outline_h_mm": o and o["h_mm"],
           "nets": len(routable)}
    if area:
        out["components_per_cm2"] = round(comps / area, 4)
        out["pads_per_cm2"] = round(pads / area, 4)
        out["connections_per_cm2_per_layer"] = round(conns / (area * max(layers, 1)), 4)
    return out, s


def scored_counts(name):
    """board -> (required count from the first stored run that has one, source file); informational."""
    got = {}
    for rel in SCORED_RUNS.get(name, []):
        p = ROOT / rel
        if not p.exists():
            continue
        rows = (json.loads(p.read_text())["rows"] if p.suffix == ".json"
                else [json.loads(x) for x in p.read_text().splitlines() if x.strip()])
        for r in rows:
            req = ((r.get("tiers") or {}).get("detail") or {}).get("required")
            if isinstance(req, int) and r["board"] not in got:
                got[r["board"]] = (req, rel)
    return got


def main(argv):
    names = argv or list(SUITES)
    (ROOT / "data" / "features").mkdir(parents=True, exist_ok=True)
    for name in names:
        sf, folder = SUITES[name]
        sp = ROOT / "eval" / "suites" / f"{sf}.json"
        suite = json.loads(sp.read_text())
        boards, unread = {}, {}
        scored = scored_counts(name)
        for b in suite["boards"]:
            d = ROOT / folder / b["id"]
            try:
                f, _ = features(d / "input.kicad_pcb")
                ref = d / "reference.kicad_pcb"
                f["human_track_mm_per_cm2_per_layer"] = None
                if b.get("reference", True) and ref.exists() and f.get("area_cm2"):
                    r = bs.summarize(ref)
                    tot = sum(r["track_length_mm"].values())
                    f["human_track_mm_per_cm2_per_layer"] = round(tot / (f["area_cm2"] * max(f["copper_layers"], 1)), 3)
                f["connections_scored"] = scored[b["id"]][0] if b["id"] in scored else None
                boards[b["id"]] = f
            except Exception as e:  # listed, never dropped
                unread[b["id"]] = f"{type(e).__name__}: {e}"[:200]
        doc = {"suite": name, "suite_file": f"eval/suites/{sf}.json",
               "suite_sha256": hashlib.sha256(sp.read_bytes()).hexdigest(),
               "board_folder": folder, "header": HEADER, "n_boards": len(suite["boards"]),
               "scored_from": sorted({v[1] for v in scored.values()}), "boards": boards, "unreadable": unread, "label": "board properties = informational (builder)"}
        (ROOT / "data" / "features" / f"{name}.json").write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
        print(json.dumps({"suite": name, "n": len(suite["boards"]), "read": len(boards), "unreadable": len(unread)}))


if __name__ == "__main__":
    main(sys.argv[1:])
