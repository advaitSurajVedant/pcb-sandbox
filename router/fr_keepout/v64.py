"""fr-keepout-v64 entry point (E396): v63 (movable bus trunks, no-session fallback) plus E394's trunk-end snap and
staggered fan-out stubs, with its switches set here so they live in committed code (the scorer passes no env).
CLI = fr_keepout's: python -m router.fr_keepout.v64 <input> <output> <budget_s> <seed> [flags...]
Switches (set unless already in the environment): PCB_E190=1, PCB_E329=1, E329_PLAN_DIR=data/trunks (v61 plans),
PCB_E394=1 (snap), PCB_E394_FANOUT=1 (staggered stubs)."""
import os
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULTS = {"PCB_WITH_RULES": "1", "PCB_E190": "1", "PCB_E329": "1", "E329_PLAN_DIR": str(ROOT / "data/trunks"), "PCB_E394": "1",
            "PCB_E394_FANOUT": "1"}


def main():
    for k, v in DEFAULTS.items():
        os.environ.setdefault(k, v)
    runpy.run_module("router.fr_keepout.__main__", run_name="__main__")


if __name__ == "__main__":
    main()
