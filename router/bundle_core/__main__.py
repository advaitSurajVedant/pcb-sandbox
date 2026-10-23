"""python3 -m router.bundle_core <input.kicad_pcb> <output.kicad_pcb> [budget_s] [seed]: step 1 = core copper only."""
import json
import shutil
import sys
from pathlib import Path

from router.fr_keepout import plan_input
from . import core, write


def main(argv):
    src, dst = Path(argv[1]), Path(argv[2])
    req = plan_input.required_path(src.parent.name) or plan_input.required_path("pcbench__" + src.parent.name)
    lanes, st = core.plan(src, req)
    write.write_lanes(src, dst, lanes)
    for ext in (".kicad_pro", ".kicad_dru"):
        if src.with_suffix(ext).exists():
            shutil.copyfile(src.with_suffix(ext), dst.with_suffix(ext))
    st["tracks_written"] = sum(len(ln["poly"]) - 1 for ln in lanes)
    print(json.dumps(st))


if __name__ == "__main__":
    main(sys.argv)
