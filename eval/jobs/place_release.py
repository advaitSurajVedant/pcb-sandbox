"""Detached entry for eval.place_suite: one placement source on one placement suite (tools/gpu-run starts scripts
under eval/ or router/, and eval/place_suite.py has package imports, so it cannot be started as a script).

  tools/gpu-run <name> uv run python eval/jobs/place_release.py <run_id> --source grid|placer --manifest M ...
takes exactly the arguments of `python -m eval.place_suite` and exits with its code. Nothing else is run: a
placer source runs its --cmd in a tree at its --commit (eval.place_suite builds that tree from the commit), so a
job runs committed code only, as tools/gpu-run requires.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from eval import place_suite  # noqa: E402

if __name__ == "__main__":
    sys.exit(place_suite.main(sys.argv[1:]))
