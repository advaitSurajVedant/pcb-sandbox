"""fr-keepout-v71 entry point (E538): v70 (v69 env, stored bus trunks off) plus the own finisher (round 1 + round 4) as the last stage.
Its time is a static share of the board's budget (PCB_FIN_STATIC=1: 2%, 20..120 s), taken off the budget before anything runs, so
Freerouting's last pass is not cut at the end; no-op when no connection is open. Freerouting settings are v70's.
CLI = fr_keepout's: python -m router.fr_keepout.v71 <input> <output> <budget_s> <seed> [flags...]"""
import os
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULTS = {"PCB_WITH_RULES": "1", "PCB_E190": "1", "PCB_E329": "1", "E329_PLAN_DIR": str(ROOT / "data/trunks"), "PCB_E513": "1",
            "PCB_E530_NOTRUNK": "1", "PCB_OWN_FINISHER": "1", "PCB_FINISHER_R4": "1", "PCB_FIN_STATIC": "1"}


def main():
    for k, v in DEFAULTS.items():
        os.environ.setdefault(k, v)
    runpy.run_module("router.fr_keepout.__main__", run_name="__main__")


if __name__ == "__main__":
    main()
