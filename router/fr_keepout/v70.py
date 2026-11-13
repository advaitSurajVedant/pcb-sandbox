"""fr-keepout-v70 entry point (E530): v69 (v63 env + PCB_E513 pad rings) with the stored bus trunks turned off by one flag,
PCB_E530_NOTRUNK=1 (trunk_fix.plan_for returns no plan, so no trunk wire is laid before Freerouting). Nothing else
differs from v69: no necks (PCB_NECK_WALLED unset), no E394 snap/stubs (those are v64).
CLI = fr_keepout's: python -m router.fr_keepout.v70 <input> <output> <budget_s> <seed> [flags...]"""
import os
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULTS = {"PCB_WITH_RULES": "1", "PCB_E190": "1", "PCB_E329": "1", "E329_PLAN_DIR": str(ROOT / "data/trunks"), "PCB_E513": "1",
            "PCB_E530_NOTRUNK": "1"}


def main():
    for k, v in DEFAULTS.items():
        os.environ.setdefault(k, v)
    runpy.run_module("router.fr_keepout.__main__", run_name="__main__")


if __name__ == "__main__":
    main()
