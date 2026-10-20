"""pcb-foii (opt-in `--fr-staged`): staged Freerouting. Stage 1 routes only the nets of predicted bundles; their wires
and vias then go into the full DSN as fixed wiring for stage 2; the final SES = stage 2's + stage 1's net wires.
All text functions; no I/O.
"""
from __future__ import annotations
import re
from router.fr_keepout import netorder

_TOK = re.compile(r'"[^"]*"|[^\s"()]+')


def _q(n: str) -> str:
    return f'"{n}"' if (not n or re.search(r'[\s()"]', n)) else n


def bundle_nets(bundles: list) -> set:
    return {n for b in bundles for n in b["nets"]}


def only_nets(text: str, keep: set) -> str:
    """DSN with every net block (and class entry) outside `keep` removed."""
    n0 = text.find("(network")
    c0 = text.find("(class", n0)
    blocks = netorder._blocks(text, n0, c0 if c0 > 0 else len(text))
    for a, b, name in reversed(blocks):
        if name not in keep:
            text = text[:a] + text[b:]
    out, i = [], 0
    for m in re.finditer(r'\(class\s+("[^"]*"|\S+)', text):
        if m.start() < i:
            continue
        j = m.end()
        while j < len(text) and text[j] != "(":
            j = text.index('"', j + 1) + 1 if text[j] == '"' else j + 1
        kept = [t for t in _TOK.findall(text[m.end():j]) if t.strip('"') in keep]
        out.append(text[i:m.end()] + " " + " ".join(kept) + "\n      ")
        i = j
    out.append(text[i:])
    return "".join(out)


def _nets_out(ses: str):
    """([(name, block_text)], start of first block, end of last block) of the network_out net blocks."""
    n0 = ses.find("(network_out")
    if n0 < 0:
        return [], -1, -1
    bl = netorder._blocks(ses, n0, len(ses))
    return [(nm, ses[a:b]) for a, b, nm in bl], (bl[0][0] if bl else -1), (bl[-1][1] if bl else -1)


def net_tokens(dsn_text: str) -> dict:
    """name -> the exact token the DSN network section writes after '(net ' (quoted or not)."""
    n0 = dsn_text.find("(network")
    out = {}
    for m in re.finditer(r'\(net\s+("[^"]*"|[^\s"()]+)', dsn_text[n0:] if n0 >= 0 else dsn_text):
        out.setdefault(m.group(1).strip('"'), m.group(1))
    return out


def fixed_wiring(ses: str, to_dsn: bool = False, tokens: dict | None = None) -> str:
    """DSN wire/via entries (type fix) for every wire and via in the SES network_out.
    to_dsn: SES coordinates are 'resolution um N' (N units per um) but DSN values are um, so divide by N
    (pcb-nq02: without it the wires land 10x off the board and Freerouting drops them)."""
    div = 1
    if to_dsn:
        m = re.search(r"\(resolution\s+um\s+(\d+)\)", ses[ses.find("(routes"):] if "(routes" in ses else ses)
        div = int(m.group(1)) if m else 1
    f = lambda v: str(int(round(int(v) / div))) if div != 1 else str(v)
    out = []
    q = (lambda n: tokens.get(n) or _q(n)) if tokens else _q
    for nm, body in _nets_out(ses)[0]:
        for m in re.finditer(r'\(wire\s*\(path\s+(\S+)\s+(\d+)([^)]*)\)', body):
            pts = " ".join(f(v) for v in m.group(3).split())
            out.append(f'    (wire (path {m.group(1)} {f(m.group(2))} {pts}) (net {q(nm)}) (type fix))')
        for m in re.finditer(r'\(via\s+("[^"]*"|\S+)\s+(-?\d+)\s+(-?\d+)', body):
            out.append(f'    (via {m.group(1)} {f(m.group(2))} {f(m.group(3))} (net {q(nm)}) (type fix))')
    return "\n".join(out)


def with_wiring(text: str, wiring: str) -> str:
    i = text.find("(wiring")
    if i < 0 or not wiring:
        return text
    k = i + len("(wiring")
    return text[:k] + "\n" + wiring + text[k:]


def merge_ses(ses2: str, ses1: str) -> str:
    """ses2 plus the net blocks of ses1 (stage-1 wires, fixed in stage 2, are absent from ses2)."""
    nets1 = _nets_out(ses1)[0]
    n2, a, b = _nets_out(ses2)
    if not nets1 or a < 0:
        return ses2
    have = {nm for nm, _ in n2}
    extra = "\n      ".join(body for nm, body in nets1 if nm not in have)
    return ses2[:b] + "\n      " + extra + ses2[b:]
