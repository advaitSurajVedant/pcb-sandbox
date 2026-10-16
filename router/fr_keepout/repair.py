"""v26 (pcb-4mam): repair loop after v25's passes, default off (`--repair`).

Score the routed board; if it is not clean, route the missing connections again with all other copper kept
(Freerouting on the exported board with its wires protected, then the grid A* fallback), score again after each
stage, keep the better board and never return a worse one. No rip-up in this step. `score_fn(path) -> tuple`
(smaller is better, e.g. the e9 scorer's (shorts, open, counted errors)); the default is the DRC gate score used
by the v9 pass.
"""
from __future__ import annotations

import shutil
import time
from pathlib import Path

from router.fr_keepout import fallback, reroute

ENABLED = False
RIPUP = False  # v28 (pcb-ykr5): rip-up stage after the grid stage (router/fr_keepout/ripup.py)
FR_RIPUP_DRC = False  # v35 (pcb-i5ps): `--fr-ripup-drc`, score the rip-up with the DRC score
FR_RIPUP = False  # v29 (pcb-gq13): rip-up, then Freerouting re-routes the region (`--fr-ripup`)
MIN_S = 45.0


def repair(out, input_board, work, deadline: float, score_fn=None, no_fanout: bool = True) -> dict:
    """Edit `out` in place. `deadline` is a time.monotonic() limit."""
    t0 = time.monotonic()
    out, input_board, work = Path(out), Path(input_board), Path(work)
    score_fn = score_fn or (lambda p: reroute._score(p, input_board, work))
    info: dict = {"stages": []}
    best = score_fn(out)
    info["before"] = best
    if deadline - time.monotonic() < MIN_S:
        info["skipped"] = "time"
        return info
    cand = work / "repair-cand.kicad_pcb"
    for ext in (".kicad_pro", ".kicad_dru"):
        if out.with_suffix(ext).exists():
            shutil.copyfile(out.with_suffix(ext), cand.with_suffix(ext))
    for stage in ("freerouting", "grid"):
        if best[1] == 0 or deadline - time.monotonic() < MIN_S / 2:
            break
        shutil.copyfile(out, cand)
        s0 = time.monotonic()
        st: dict = {"stage": stage}
        try:
            if stage == "freerouting":
                r = reroute.reroute(cand, input_board, input_board, input_board, work, [],
                                    deadline - time.monotonic() - 10, no_fanout, rounds=1)
                st["rounds"] = r.get("rounds")
            else:
                r = fallback.fallback(cand, input_board, deadline - 5)
                st["added"] = r.get("added")
        except Exception as e:  # noqa: BLE001 - optional pass
            st["error"] = f"{type(e).__name__}: {str(e)[:150]}"
            info["stages"].append(st)
            continue
        sc = score_fn(cand)
        st["score"] = sc
        st["s"] = round(time.monotonic() - s0, 1)
        if sc < best:
            shutil.copyfile(cand, out)
            best = sc
            st["accepted"] = True
        info["stages"].append(st)
    if RIPUP and best[1] > 0 and deadline - time.monotonic() > 25:
        from router.fr_keepout import ripup
        try:
            ri = ripup.ripup(out, input_board, work, deadline, score_fn)
            info["ripup"] = ri
            best = ri["after"]
        except Exception as e:  # noqa: BLE001 - optional pass
            info["ripup_error"] = f"{type(e).__name__}: {str(e)[:150]}"
    cand.unlink(missing_ok=True)
    for ext in (".kicad_pro", ".kicad_dru", ".kicad_prl"):
        cand.with_suffix(ext).unlink(missing_ok=True)
    info["after"] = best
    info["s"] = round(time.monotonic() - t0, 1)
    return info
