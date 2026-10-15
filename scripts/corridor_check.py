"""pcb-fpxu step 4: corridors on the 11 fast-loop boards (informational). System python3 (pcbnew).
Writes runs/builder/pcb-fpxu/step4/corridors.json; prints one JSON summary."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.fr_keepout import groups, coarse_grid, plan_input, corridors  # noqa: E402
from router.learn.label_boards import fixture_path  # noqa: E402

TARGETS = ["4_digit_hex_display_4_digit_display", "ponchoeduciaaiot_ponchoeduciaaiot", "kitspace_Control_20Board",
           "mppt-2420-hc_mppt-2420-hc", "pwm-2420-lus_pwm-2420-lus", "74Logic_SA_ADC_SA-ADC"]
CLEAN = ["AmpOne_dev-AmpOne", "tiny-8088_Computer", "deskbot_breakout", "mini-whip_mini-whip",
         "prog-cc-100mA_prog-cc-100mA"]


def one(bid):
    p = fixture_path(bid)
    req = plan_input.required_path("pcbench__" + bid) or plan_input.required_path(bid)
    if p is None:
        return {"board": bid, "error": "no fixture"}
    d = plan_input.load(p, req)
    d["segments"] = []  # raw.kicad_pcb is the designer's routed board: its copper is not an obstacle to plan around
    pitch = d["width"] + d["clearance"]
    gs = groups.find_groups(d["conns"], pitch, reach_pitches=4.0, strict=True)
    layers = ["F.Cu", "B.Cu"]
    grid = coarse_grid.CoarseGrid(d["bbox"], 4 * pitch, pitch, layers)
    grid.add_board(d, layers)
    r = corridors.place_corridors(gs, grid, {"pitch": pitch}, d["conns"])
    at_cap = sum(1 for k, v in r["used"].items() if grid.capacity(*k) - v <= 0)
    return {"board": bid, "required": req is not None, "groups": len(gs), "placed": len(r["placed"]),
            "left": len(r["left"]), "lanes_placed": sum(x["lanes"] for x in r["placed"]),
            "lanes_left": sum(len(gs[i]["conns"]) for i in r["left"]), "cells_at_capacity": at_cap,
            "used_sides": len(r["used"]), "grid": [grid.nx, grid.ny]}


def main():
    rows = [dict(one(b), role="target") for b in TARGETS] + [dict(one(b), role="clean") for b in CLEAN]
    out = ROOT / "runs/builder/pcb-fpxu/step5"
    out.mkdir(parents=True, exist_ok=True)
    (out / "corridors.json").write_text(json.dumps(rows, indent=1))
    for role in ("target", "clean"):
        rs = [r for r in rows if r["role"] == role and "groups" in r]
        print(role, sum(r["placed"] for r in rs), "of", sum(r["groups"] for r in rs), "groups placed;",
              sum(r["lanes_placed"] for r in rs), "of", sum(r["lanes_placed"] + r["lanes_left"] for r in rs), "lanes")


if __name__ == "__main__":
    main()
