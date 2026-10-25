"""E105: Freerouting's first job gets the time the later connecting stages don't need.

Off by default. PCB_E105_FR_TIME=1: job timeout = budget - elapsed - reserve, reserve = max(FLOOR_S, FRACTION x budget)
(E102 plain run on Aleste: fallback 689 s + pour 324 s = 1013 s of 4956 s = 0.204). Plain v40 stops Freerouting at
about two thirds of the budget.
"""
import os

FLOOR_S = 300.0
FRACTION = 0.205
GRACE_FRAC, GRACE_MIN_S = 0.02, 10.0


def enabled() -> bool:
    return os.environ.get("PCB_E105_FR_TIME") == "1"


def reserve_s(budget_s: float) -> float:
    return max(FLOOR_S, FRACTION * budget_s)


def plan(budget_s: float, elapsed_s: float) -> tuple[float, int]:
    """(hard limit, job_timeout) in seconds from now, same shape as eval.baselines.freerouting.plan."""
    job = int(budget_s - elapsed_s - reserve_s(budget_s))
    if job < 5:
        return float(job), job
    return job + max(GRACE_MIN_S, GRACE_FRAC * job), job
