"""Strip a routed KiCad board to a routing input.

Removes segment/arc/via items, zone fill data and teardrop zones (KiCad 9 stores teardrops as zones whose
attr holds a teardrop item). Everything else (footprints, zone outlines, rules, setup) is kept; units and format
are unchanged. Output is eval.sexpr.dump of the parsed tree, as in eval/suites/build.py.

CLI: python3 scripts/strip_board.py <in.kicad_pcb> <out.kicad_pcb>   (prints one JSON line)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from eval import geom, sexpr  # noqa: E402
from eval.suites import build  # noqa: E402


def strip_tree(tree) -> dict:
    n_cu = sum(1 for c in tree if sexpr.head(c) in geom.COPPER_KINDS)
    geom.strip_copper(tree)
    return {"copper_removed": n_cu, "teardrops_removed": build.strip_teardrops(tree)}


def strip_board(src, dst) -> dict:
    tree = sexpr.parse_file(src)
    info = strip_tree(tree)
    Path(dst).parent.mkdir(parents=True, exist_ok=True)
    Path(dst).write_text(sexpr.dump(tree) + "\n")
    return info


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    print(json.dumps(strip_board(sys.argv[1], sys.argv[2])))
