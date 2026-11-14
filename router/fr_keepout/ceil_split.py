"""E536 (flag PCB_CEIL_SPLIT=1, default off): on a board whose budget hit the time ceiling, Freerouting's job ends at the end of its
last full pass, the reroute rounds are skipped, and the seconds this frees go to the last pass (e190) as a fixed reserve.
Every figure is a share of the board's budget (measured on the one board with a budget this long: 9872 s)."""
from __future__ import annotations

import os

MIN_BUDGET_S = 8000.0          # predicate: only boards with a budget this long (dev-v2-rs2: one board; karabas 3674 is not touched)
REF_S = 9872.0                 # budget the shares were measured at
FR_JOB_SHARE = 5900.0 / REF_S  # Freerouting job_timeout: end of its last full pass (pass 7 ended 5875 s into FR) = 0.598 of the budget
REROUTE_SHARE = 531.0 / REF_S  # seconds the (kept-nothing) reroute rounds used
FALLBACK_SHARE = 977.0 / REF_S  # fallback's v70 seconds: the cap, so it cannot eat the freed time
E190_BASE_S = 600.0            # v70's e190 reserve, min(600, 6% budget)


def enabled(budget_s: float, env=None) -> bool:
    env = os.environ if env is None else env
    return env.get("PCB_CEIL_SPLIT") == "1" and budget_s >= MIN_BUDGET_S


def fr_job_s(budget_s: float, base_job_s: float) -> int:
    return int(min(base_job_s, FR_JOB_SHARE * budget_s))


def freed_s(budget_s: float, base_job_s: float) -> float:
    return (base_job_s - fr_job_s(budget_s, base_job_s)) + REROUTE_SHARE * budget_s


def e190_reserve_s(budget_s: float, base_job_s: float) -> float:
    return E190_BASE_S + freed_s(budget_s, base_job_s)


def fallback_cap_s(budget_s: float) -> float:
    return FALLBACK_SHARE * budget_s
