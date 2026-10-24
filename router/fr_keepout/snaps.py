"""Step snapshots (pcb 8.1, E079): with PCB_STAGES=1 the board after each stage goes to stages/ beside the output
board, as NN-<stage>.kicad_pcb, with one line per snapshot in stages/trace.jsonl. Unset: does nothing."""
from __future__ import annotations

import json
import os
import shutil
import time
from pathlib import Path

_T0 = None
_N = 0


def reset() -> None:
    global _T0, _N
    _T0, _N = time.monotonic(), 0


def snap(out, stage: str) -> None:
    global _T0, _N
    if os.environ.get("PCB_STAGES") != "1":
        return
    try:
        out = Path(out)
        if not out.exists():
            return
        if _T0 is None:
            reset()
        d = out.resolve().parent / "stages"
        d.mkdir(exist_ok=True)
        if _N == 0:
            (d / "trace.jsonl").write_text("")
        _N += 1
        name = "%02d-%s.kicad_pcb" % (_N, stage)
        shutil.copyfile(out, d / name)
        with open(d / "trace.jsonl", "a") as f:
            f.write(json.dumps({"file": name, "stage": stage, "t_s": round(time.monotonic() - _T0, 2)}) + "\n")
    except Exception:  # a snapshot never costs the board
        pass
