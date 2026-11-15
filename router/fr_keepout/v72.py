"""fr-keepout-v72 entry point (E560): v71 exactly, plus Freerouting's via cost 25 (default 50) via PCB_E143_VIA=25.
Nothing else differs from v71 (same env defaults, no necks/rings/direction cost/trunks).
CLI = fr_keepout's: python -m router.fr_keepout.v72 <input> <output> <budget_s> <seed> [flags...]"""
import os

from router.fr_keepout import v71

VIA_COST = "25"


def main():
    os.environ.setdefault("PCB_E143_VIA", VIA_COST)
    v71.main()


if __name__ == "__main__":
    main()
