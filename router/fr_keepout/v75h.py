"""fr-keepout-v75h entry point (E567): v75 plus PCB_E571_HOLE_CLR=1 for both arms (v74 base). Not registered."""
import sys

from router.fr_keepout import two_arm

EXTRA_ENV = {"PCB_E571_HOLE_CLR": "1"}


def main():
    inp, out, budget = sys.argv[1], sys.argv[2], float(sys.argv[3])
    seed = sys.argv[4] if len(sys.argv) > 4 else "0"
    two_arm.run(inp, out, budget, seed, sys.argv[5:], tag="v75h", extra_env=EXTRA_ENV)


if __name__ == "__main__":
    main()
