"""pcb 8.2 (E099): time limits as shares of the board's budget, loops that run while they make progress.

Off by default (Router v40's fixed seconds). `--time-shares` calls apply(budget_s) once at the start of route():
each fixed limit becomes max(old seconds, share x budget_s), the share being old / 300 s (the budget those numbers
were tuned for), and the loops that had a fixed count (reroute rounds, fallback tries, rip-up targets) go on past it
while they still make progress: they stop when the last STOP_AFTER rounds gained nothing (or the time ends).
"""
from router.fr_keepout import fallback, reroute, ripup

ENABLED = False
WINDOW = False        # E102 (v50): loops stop when no connection was made in the last WINDOW_S
WINDOW_S = 60.0
MIN_WINDOW_S = 60.0
WINDOW_FRAC = 0.02
REF_BUDGET_S = 300.0
# (module, attribute) -> the old fixed seconds
_LIMITS = {(reroute, "MAX_FR_S"): 120.0, (fallback, "PER_CONN_S"): 40.0,
           (ripup, "TRY_S"): 90.0, (ripup, "FR_TRY_S"): 120.0}
STOP_AFTER = 2          # rounds without progress that end a loop
MAX_ROUNDS_PROGRESS = 40  # reroute rounds cap while progress continues (each round is one Freerouting run)


def share(old_s: float, budget_s: float) -> float:
    return max(old_s, old_s / REF_BUDGET_S * budget_s)


def stalled(t_gain: float) -> bool:
    """E102: True when window mode is on and nothing was connected since t_gain (a time.monotonic() value)."""
    import time
    return WINDOW and time.monotonic() - t_gain > WINDOW_S


def apply_window(budget_s: float) -> dict:
    """E102 (v50): per-item limits stay at v40's seconds; every repair loop runs while it connected something in its
    last max(60 s, 2 % of the budget)."""
    global ENABLED, WINDOW, WINDOW_S
    ENABLED, WINDOW = True, True
    WINDOW_S = max(MIN_WINDOW_S, WINDOW_FRAC * budget_s)
    reroute.PROGRESS_LOOP = fallback.PROGRESS_LOOP = ripup.PROGRESS_LOOP = True
    return {"window_s": round(WINDOW_S, 1)}


def apply(budget_s: float) -> dict:
    global ENABLED
    ENABLED = True
    out = {}
    for (mod, name), old in _LIMITS.items():
        v = share(old, budget_s)
        setattr(mod, name, v)
        out[mod.__name__.split(".")[-1] + "." + name] = round(v, 1)
    out["grid_ripup_s"] = round(share(120.0, budget_s), 1)
    reroute.PROGRESS_LOOP = True
    fallback.PROGRESS_LOOP = True
    ripup.PROGRESS_LOOP = True
    return out
