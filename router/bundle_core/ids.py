"""Board id candidates for the required-connections lookup (no pcbnew)."""
from pathlib import Path


def board_ids(src):
    """Board id candidates: the harness input is <run>/dev-v2-rs2/<board>/s0/input.kicad_pcb, the suite's is <board>/."""
    src = Path(src)
    out = []
    for n in (src.parent.name, src.parent.parent.name):
        out += [n, "pcbench__" + n]
    return out
