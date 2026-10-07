"""Null candidate: returns the input unchanged (no routing). Floor for every suite and a harness self-test.

CLI: python3 -m eval.baselines.null <input.kicad_pcb> <output.kicad_pcb> [ignored args...]
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

if __name__ == "__main__":
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    shutil.copyfile(src, dst)
    print(json.dumps({"baseline": "null", "output": "input unchanged"}))
