"""E595 pre-route gate: per layout P0 + KiCad DRC of the placed board; shorts, zero-gap contacts, free v pinned.
usage: uv run python scripts/e595_gate.py  (reads runs/e595/<b>/plan.json, merges to runs/e595/plan.json, writes preroute_gate.json)"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import placement  # noqa: E402

V10 = ROOT / "runs/eval/joint-search-v10-place-v2-rs2-e14-pin74-r1/place-v2-rs2"
CONTACT = {"shorting_items", "clearance", "hole_clearance", "copper_edge_clearance", "solder_mask_bridge"}
ZERO = re.compile(r"actual (\d+(?:\.\d+)?) mm")


def refs_of(v):
    return [m.group(1) for it in v["items"] for m in [re.search(r" of (\S+)(?: on \S+)?$", it["description"])] if m]


def main():
    layouts, gate = [], []
    for b in ("cb2", "nav", "vga", "avr"):
        p = json.load(open(ROOT / "runs/e595" / b / "plan.json"))
        layouts += p["layouts"]
    for L in layouts:
        S = V10 / L["board"] / "place"
        d = ROOT / L["dir"]
        kj = d / "p0_drc.json"
        r = placement.check(S / "input.kicad_pcb", d / "placed.kicad_pcb", S / "fixed.json", workdir=d, keep_drc_json=kj)
        rep = json.load(open(kj))
        pinned = set(L["pinned"])
        rows = {"shorts": 0, "zero_gap": 0, "pinned_touch": 0, "free_touch": 0, "detail": []}
        for v in rep["violations"]:
            if v["type"] not in CONTACT or v["severity"] != "error" and v["type"] != "solder_mask_bridge":
                continue
            m = ZERO.search(v["description"])
            zero = v["type"] == "shorting_items" or (m is not None and float(m.group(1)) == 0.0)
            if not zero:
                continue
            rows["shorts" if v["type"] == "shorting_items" else "zero_gap"] += 1
            rs = refs_of(v)
            side = "pinned" if pinned & set(rs) else "free"
            rows[side + "_touch"] += 1
            if len(rows["detail"]) < 6:
                rows["detail"].append("%s %s %s" % (v["type"], "/".join(rs), side))
        gate.append({"board": L["board"], "arm": L["arm"], "setting": L["setting"], "p0": bool(r["P0_ok"]), **rows})
    out = ROOT / "runs/e595"
    json.dump(gate, open(out / "preroute_gate.json", "w"), indent=1)
    json.dump({"layouts": layouts}, open(out / "plan_merged.json", "w"), indent=1)
    bad = [g for g in gate if g["shorts"] or g["zero_gap"] or not g["p0"]]
    print(json.dumps({"n": len(gate), "bad": len(bad), "free_bad": sum(1 for g in bad if g["free_touch"])}))


main()
