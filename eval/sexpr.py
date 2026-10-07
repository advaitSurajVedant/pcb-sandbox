"""Minimal S-expression reader/writer for KiCad files (no external packages).

parse(text) -> nested lists. Atoms are `str` (bare symbols and numbers, kept as text) or `Q` (quoted strings,
a `str` subclass), so a net named "1" stays distinguishable from the number 1.
dump(node) -> text that parse() reads back to an equal tree (not byte-identical to KiCad's formatting).
"""
from __future__ import annotations

import re

__all__ = ["Q", "parse", "parse_file", "dump", "head", "children", "find", "find_all", "atom"]

_TOKEN = re.compile(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+', re.S)
_UNESC = re.compile(r"\\(.)", re.S)
_ESC_MAP = {"n": "\n", "t": "\t", "r": "\r"}


class Q(str):
    """A quoted string atom."""

    __slots__ = ()

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"Q({str.__repr__(self)})"


def _unquote(tok: str) -> Q:
    body = tok[1:-1]
    if "\\" in body:
        body = _UNESC.sub(lambda m: _ESC_MAP.get(m.group(1), m.group(1)), body)
    return Q(body)


def parse(text: str) -> list:
    """Parse one top-level S-expression (KiCad files contain exactly one)."""
    stack: list[list] = []
    root = None
    for m in _TOKEN.finditer(text):
        tok = m.group(0)
        if tok == "(":
            node: list = []
            if stack:
                stack[-1].append(node)
            stack.append(node)
        elif tok == ")":
            if not stack:
                raise ValueError(f"unbalanced ')' at offset {m.start()}")
            done = stack.pop()
            if not stack:
                root = done
                rest = text[m.end():].strip()
                if rest:
                    raise ValueError(f"trailing data after top-level expression at offset {m.end()}")
                break
        elif tok[0] == '"':
            if not stack:
                raise ValueError("atom outside any list")
            stack[-1].append(_unquote(tok))
        else:
            if not stack:
                raise ValueError(f"atom outside any list: {tok[:40]!r}")
            stack[-1].append(tok)
    if stack or root is None:
        raise ValueError("unbalanced '(' or empty input")
    return root


def parse_file(path) -> list:
    with open(path, encoding="utf-8") as f:
        return parse(f.read())


def _quote(s: str) -> str:
    s = s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
    return f'"{s}"'


def dump(node, indent: int = 0) -> str:
    """Serialize; lists whose children are all atoms go on one line, others are indented with tabs."""
    if isinstance(node, Q):
        return _quote(node)
    if isinstance(node, str):
        return node
    if all(not isinstance(c, list) for c in node):
        return "(" + " ".join(dump(c) for c in node) + ")"
    pad = "\t" * (indent + 1)
    parts = []
    line = []
    for c in node:
        if isinstance(c, list):
            if line:
                parts.append(" ".join(line))
                line = []
            parts.append("\n" + pad + dump(c, indent + 1))
        else:
            line.append(dump(c))
    if line:
        parts.append(" ".join(line))
    head_atoms = []
    while parts and not parts[0].startswith("\n"):
        head_atoms.append(parts.pop(0))
    return "(" + " ".join(head_atoms) + "".join(parts) + "\n" + "\t" * indent + ")"


def head(node) -> str | None:
    """First atom of a list node (its keyword), or None."""
    if isinstance(node, list) and node and isinstance(node[0], str):
        return str(node[0])
    return None


def children(node, name: str | None = None) -> list[list]:
    """List children of `node`, optionally only those whose keyword is `name`."""
    return [c for c in node[1:] if isinstance(c, list) and (name is None or head(c) == name)]


def find(node, name: str):
    """First child list with keyword `name`, or None."""
    for c in node[1:]:
        if isinstance(c, list) and head(c) == name:
            return c
    return None


find_all = children


def atom(node, i: int = 1, default=None):
    """The i-th element of a list node if it is an atom, else default."""
    if isinstance(node, list) and len(node) > i and not isinstance(node[i], list):
        return node[i]
    return default
