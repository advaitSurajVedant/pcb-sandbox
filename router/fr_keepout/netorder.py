"""pcb-foii (grouping-model-v1, opt-in `--fr-bundle-first`): net order of the DSN network section.

reorder(dsn_text, bundles): the `(net ...)` blocks of the network section whose net is in a predicted bundle come
first, the widest bundle (most connections) first, nets inside a bundle in bundle order; all other nets follow in
the exported order. Text outside the net blocks is untouched; with no bundle the text is returned unchanged.
"""
from __future__ import annotations


def _blocks(text: str, start: int, end: int):
    """[(a, b, name)] for the top-level `(net NAME ...)` blocks between start and end."""
    out, i = [], start
    while True:
        a = text.find("(net ", i, end)
        if a < 0:
            return out
        d, j = 0, a
        while j < end:
            c = text[j]
            if c == '"':
                j = text.index('"', j + 1)
            elif c == "(":
                d += 1
            elif c == ")":
                d -= 1
                if d == 0:
                    break
            j += 1
        head = text[a + 5:j].lstrip()
        name = head[1:head.index('"', 1)] if head.startswith('"') else head.split()[0]
        out.append((a, j + 1, name))
        i = j + 1


def reorder(text: str, bundles: list) -> tuple[str, int]:
    """-> (new text, number of nets moved to the front)."""
    n0 = text.find("(network")
    if n0 < 0 or not bundles:
        return text, 0
    c0 = text.find("(class", n0)
    end = c0 if c0 > 0 else len(text)
    blocks = _blocks(text, n0, end)
    if not blocks:
        return text, 0
    rank: dict = {}
    for bi, b in enumerate(sorted(enumerate(bundles), key=lambda x: (-len(x[1]["conns"]), x[0]))):
        for n in b[1]["nets"]:
            rank.setdefault(n, (bi, len(rank)))
    first = sorted([b for b in blocks if b[2] in rank], key=lambda b: rank[b[2]])
    if not first:
        return text, 0
    rest = [b for b in blocks if b[2] not in rank]
    seq = first + rest
    gaps = [text[blocks[k][1]:blocks[k + 1][0]] for k in range(len(blocks) - 1)] + [""]
    body = "".join(text[b[0]:b[1]] + g for b, g in zip(seq, gaps))
    return text[:blocks[0][0]] + body + text[blocks[-1][1]:], len(first)
