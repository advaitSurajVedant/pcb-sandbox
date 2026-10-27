"""E161: Router v40 as now (budget_s = the e13 budget), then, only if opens remain, the E155 plan path (E136 plan, 15% take-back,
Freerouting) from the bare board in the rest of the total budget (PCB_E161_TOTAL_S, 6 s per connection); the board with fewer
(shorts, opens, DRC errors) under the board's own rules is kept. Boards v40 finishes with 0 opens are never touched."""
import json
import os
import shutil
import sys
import time
from pathlib import Path

MIN_LEFT_S = 150.0   # less than this left after v40: the plan cannot do anything useful, skip


RULES_ROOT = Path(__file__).resolve().parents[2] / "runs/structure-freeze/dev-v2-rs2"


def rules_board(inp, out) -> Path:
    """The board whose .kicad_pro/.kicad_dru are the rules: the input if it has a project file beside it, else the Referee's
    rules dir copy of the board named like the run dir (E152's counting error: no project file = KiCad's 0.2 mm default)."""
    inp = Path(inp)
    if inp.with_suffix(".kicad_pro").is_file():
        return inp
    cand = RULES_ROOT / Path(out).resolve().parent.name / "input.kicad_pcb"
    return cand if cand.is_file() else inp


def score(board, rules_from) -> tuple:
    """(shorts, unconnected, errors) of a board under the rules beside rules_from (the scorer's own policy)."""
    from eval import drc, metrics
    s = drc.run(str(board), rules_from=str(rules_from), severity_overrides=metrics.POLICY)
    return (int(s["shorts"]), int(s["unconnected"]), int(s["errors"]))


def hybrid(inp, out, budget_s, seed, t0, v40_info, plan_route) -> dict:
    """v40 has written `out`. plan_route(inp, plan_out, left_s, seed) -> info runs the plan path. Returns the e161 record."""
    rec = {"v40_budget_s": budget_s}
    total = float(os.environ.get("PCB_E161_TOTAL_S", "0") or 0) or 2.0 * budget_s
    rec["total_s"] = total
    try:
        rules = rules_board(inp, out)
        rec["rules_from"] = str(rules)
        sv = score(out, rules)
    except Exception as e:  # noqa: BLE001
        rec["error"] = "score v40: %s" % str(e)[:200]
        print("e161: " + rec["error"], file=sys.stderr, flush=True)
        return rec
    rec["v40"] = list(sv)
    left = total - (time.monotonic() - t0)
    if sv[1] == 0 and sv[0] == 0:
        rec["plan_run"] = False
        print("e161: v40 finished with 0 opens, plan not run", file=sys.stderr, flush=True)
        return rec
    if left < MIN_LEFT_S:
        rec["plan_run"] = False
        rec["skip"] = "left %.0f s" % left
        print("e161: opens %d, %.0f s left, plan skipped" % (sv[1], left), file=sys.stderr, flush=True)
        return rec
    work = Path(out).resolve().parent / "e161-plan"
    work.mkdir(parents=True, exist_ok=True)
    pout = work / "routed.kicad_pcb"
    rec["plan_run"] = True
    rec["plan_left_s"] = round(left)
    print("e161: v40 opens %d shorts %d errors %d; plan in %.0f s" % (sv[1], sv[0], sv[2], left), file=sys.stderr, flush=True)
    try:
        pinfo = plan_route(inp, pout, left - 30.0, seed)   # 30 s kept for the DRC of both boards
        sp = score(pout, rules)
    except Exception as e:  # noqa: BLE001
        rec["error"] = "plan: %s" % str(e)[:200]
        print("e161: " + rec["error"], file=sys.stderr, flush=True)
        return rec
    rec["plan"] = list(sp)
    rec["plan_info"] = {k: pinfo.get(k) for k in ("e136",) if isinstance(pinfo, dict)}
    rec["kept"] = "plan" if sp < sv else "v40"   # tuple order: shorts, opens, errors
    if sp < sv:
        shutil.copyfile(pout, out)
    print("e161: plan %s vs v40 %s -> keep %s" % (list(sp), list(sv), rec["kept"]), file=sys.stderr, flush=True)
    return rec
