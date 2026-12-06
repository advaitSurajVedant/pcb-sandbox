"""fr-keepout-v75 entry point (E567): two-arm pick on v73 settings, built on two_arm.run (per-arm info/logs/boards kept,
polled runtimes, stages copied). Not registered until the E567 check passes.
CLI: python -m router.fr_keepout.e567_v75 <input> <output> <budget_s> <seed> [flags...]"""
import sys

from router.fr_keepout import two_arm

EXTRA_ENV: dict = {}


def main():
    inp, out, budget = sys.argv[1], sys.argv[2], float(sys.argv[3])
    seed = sys.argv[4] if len(sys.argv) > 4 else "0"
    two_arm.run(inp, out, budget, seed, sys.argv[5:], tag="v75", extra_env=EXTRA_ENV)


if __name__ == "__main__":
    main()
