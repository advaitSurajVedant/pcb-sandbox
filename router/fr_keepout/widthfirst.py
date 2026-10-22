"""pcb-qehh (window step 6, opt-in `--widest-first`, default off): net order of the DSN network section.

Nets whose class width is above the board's narrowest class width come first, the widest first (stable: nets of equal
width keep the exported order); all other nets follow in the exported order. Text outside the net blocks is
untouched; with one width on the board the text is returned unchanged. Program.md 1b: the widest nets first.
"""
from __future__ import annotations

ENABLED = False


def reorder(text: str) -> tuple[str, int]:
    """-> (new text, number of nets moved to the front)."""
    from router.fr_keepout import keepout, netorder
    n0 = text.find("(network")
    if n0 < 0:
        return text, 0
    c0 = text.find("(class", n0)
    end = c0 if c0 > 0 else len(text)
    blocks = netorder._blocks(text, n0, end)
    cw = keepout.dsn_class_widths(text)
    if not blocks or not cw:
        return text, 0
    base = min(cw.values())
    wide = [b for b in blocks if cw.get(b[2], base) > base]
    if not wide:
        return text, 0
    wide.sort(key=lambda b: -cw[b[2]])
    ids = {id(b) for b in wide}
    seq = wide + [b for b in blocks if id(b) not in ids]
    gaps = [text[blocks[k][1]:blocks[k + 1][0]] for k in range(len(blocks) - 1)] + [""]
    body = "".join(text[b[0]:b[1]] + g for b, g in zip(seq, gaps))
    return text[:blocks[0][0]] + body + text[blocks[-1][1]:], len(wide)
