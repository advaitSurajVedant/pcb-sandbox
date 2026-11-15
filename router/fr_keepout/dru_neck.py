"""E555 (default off, PCB_DRU_NECK=1): carry the board's own .kicad_dru neck widths into the DSN.

A dru rule `(rule "..." (condition "A.NetName == 'x' || A.NetName == 'y'") (constraint track_width (min W)))` is a net-wide
width (its condition has no area term, so it is NOT scoped to a footprint: KiCad applies it along the whole net). Rules are read in
file order, a later rule wins (KiCad's rule). Only conditions that are a pure disjunction of A.NetName == '<net>' are read; any other
condition is skipped. A net whose effective dru width is below its DSN class width moves into a narrow copy of its class
(neck_walled.apply force=...). SES import widens only to the final DSN's widths, so the narrow wire stays narrow (never back to class).
"""
from __future__ import annotations

import os
import re
from pathlib import Path

_RULE = re.compile(r'\(rule\s+"[^"]*"\s*(?:\(condition\s+"([^"]*)"\)\s*)?\(constraint\s+track_width\s+\(min\s+([\d.]+)\s*mm\)\)\s*\)')
_NET = re.compile(r"A\.NetName\s*==\s*'([^']*)'")


def enabled() -> bool:
    return os.environ.get("PCB_DRU_NECK") == "1"


def widths(dru_path) -> dict:
    """{net: effective track_width min (mm)} from the dru's net-only width rules, last rule wins."""
    p = Path(dru_path)
    if not p.exists():
        return {}
    out = {}
    for line in p.read_text().splitlines():
        if line.lstrip().startswith("#"):
            continue
        m = _RULE.search(line)
        if not m or not m.group(1):
            continue
        cond = m.group(1)
        if _NET.sub("", cond).replace("||", "").strip():   # anything but a disjunction of net names
            continue
        for n in _NET.findall(cond):
            out[n] = float(m.group(2))
    return out


def apply(text: str, tree, inp) -> tuple[str, dict]:
    from router.fr_keepout import neck_walled
    w = widths(Path(inp).with_suffix(".kicad_dru"))
    if not w:
        return text, {"dru_nets": 0}
    text2, info = neck_walled.apply(text, tree, 0.0, None, force=w)
    info["dru_nets"] = len(w)
    return text2, info
