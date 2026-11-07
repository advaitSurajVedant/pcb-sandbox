"""fr-keepout-v65 entry point (E398): v64 plus the trunk cut: the most-crossed planned trunk runs (share per board in
data/e398_cut.json, committed) go back to Freerouting as plain nets (router/fr_keepout/trunk_cut.py).
CLI = fr_keepout's: python -m router.fr_keepout.v65 <input> <output> <budget_s> <seed> [flags...]
Sets PCB_E398_CUT (unless already set) on top of v64's switches."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    os.environ.setdefault("PCB_E398_CUT", str(ROOT / "data/e398_cut.json"))
    from router.fr_keepout import v64
    v64.main()


if __name__ == "__main__":
    main()
