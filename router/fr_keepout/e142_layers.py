"""E142: hand a layer plan to Freerouting through the DSN. plan = {net name: "F.Cu" | "B.Cu"}.
Freerouting 2.4.1 reads (circuit (use_layer X)) of a class (parser.Network -> NetClass active routing layers), so each class
that holds planned nets is split: its other nets stay, each layer's planned nets move to a copy of the class (same width,
clearance, via) named <class>_e142_<F|B> with (use_layer <layer>) added. Only a net whose pads all reach its layer may be
planned (scripts/e142_plan.py checks that); a net that cannot reach every pad on one layer would be left open."""
from __future__ import annotations

import re

_TOK = re.compile(r'"[^"]*"|[^\s()"]+')


def _match(text: str, i: int) -> int:
    """index just past the paren that closes the one at text[i] (quotes respected)."""
    d, q = 0, False
    for j in range(i, len(text)):
        c = text[j]
        if c == '"':
            q = not q
        elif not q:
            if c == "(":
                d += 1
            elif c == ")":
                d -= 1
                if d == 0:
                    return j + 1
    return len(text)


def _open(body: str) -> int:
    """index of the first "(" after the class keyword that is not inside quotes (net names hold parentheses)."""
    q = False
    for j in range(1, len(body)):
        if body[j] == '"':
            q = not q
        elif body[j] == "(" and not q:
            return j
    return len(body) - 1


def layer_names(text: str) -> dict[str, str]:
    """KiCad F.Cu / B.Cu -> the DSN's own token for the first / last (layer ...) of (structure) (Front/Back, "F.Cu-L1", ...)."""
    i = text.find("(structure")
    toks = re.findall(r'\(layer\s+("[^"]*"|[^\s()"]+)', text[i:_match(text, i)] if i >= 0 else "")
    if not toks:
        return {"F.Cu": "F.Cu", "B.Cu": "B.Cu"}
    return {"F.Cu": toks[0], "B.Cu": toks[-1]}


def apply(text: str, plan: dict[str, str], no_via: bool = False) -> tuple[str, dict]:
    stats = {"classes_split": 0, "nets": 0}
    plan = {**plan, **{n.replace("{", "").replace("}", ""): l for n, l in plan.items()}}   # DSN keeps KiCad's "~{M1}"; the board parser's name is "~M1"
    names = layer_names(text)
    out, pos = [], 0
    n0 = text.find("(network")
    if n0 < 0 or not plan:
        return text, stats
    for m in re.finditer(r"\(class\s", text[n0:]):
        s = n0 + m.start()
        if s < pos:
            continue
        e = _match(text, s)
        body = text[s:e]
        # header = name + net tokens, up to the first nested "(" (circuit / rule)
        h_end = _open(body)
        head = body[len("(class"):h_end]
        toks = _TOK.findall(head)
        name, nets = toks[0], toks[1:]
        by = {"F.Cu": [], "B.Cu": []}
        keep = []
        for t in nets:
            n = t[1:-1] if t.startswith('"') else t
            (by[plan.get(n) or plan.get(n.replace("{", "").replace("}", ""))] if (plan.get(n) or plan.get(n.replace("{", "").replace("}", ""))) in by else keep).append(t)
        if not by["F.Cu"] and not by["B.Cu"]:
            continue
        tail = body[h_end:-1]   # (circuit ...) (rule ...) without the class's closing paren
        new = ["(class %s %s\n%s)" % (name, " ".join(keep), tail)] if keep else []
        for lay, ts in by.items():
            if not ts:
                continue
            t2 = re.sub(r"\(circuit", "(circuit\n        (use_layer %s)" % names[lay], tail, count=1) if "(circuit" in tail \
                else "(circuit (use_layer %s))\n%s" % (names[lay], tail)
            if no_via:
                t2 = re.sub(r"\(use_via[^)]*\)", "", t2)
            new.append("(class %s_e142_%s %s\n%s)" % (name.strip('"'), lay[0], " ".join(ts), t2))
            stats["nets"] += len(ts)
        out.append(text[pos:s])
        out.append("\n    ".join(new))
        pos = e
        stats["classes_split"] += 1
    out.append(text[pos:])
    return "".join(out), stats
