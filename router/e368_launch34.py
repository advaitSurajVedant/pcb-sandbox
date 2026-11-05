"""E368 launcher: sets its own env and runs ONLY the PICK arm (reserved lay; plain lay when a wire fails; keep the better) on the lay boards.
Nothing runs on import. E368_BOARDS (comma list) limits the boards; default is all lay boards."""
import os
import runpy
import sys


def main():
    os.environ.update(E364_POPSCALE="8000", E348_LOG="1")
    os.environ.setdefault("E360_OUT", "runs/builder/e368/job34")
    sys.argv = ["router/e360_lay.py", "--arms", "PICK", "--procs", os.environ.get("E368_PROCS", "8")]
    if os.environ.get("E368_BOARDS"):
        sys.argv += ["--boards", os.environ["E368_BOARDS"]]
    runpy.run_path("router/e360_lay.py", run_name="__main__")


if __name__ == "__main__":
    main()
