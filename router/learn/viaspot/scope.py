"""E249: limit what Freerouting must connect. Nets not in `keep` keep their wires and vias (fixed obstacles) but get one pin
in the DSN network section, so they add no connection to route."""
import re

_NET = re.compile(r'(\(net\s+("[^\n]*?"|[^\s()"]+)\s*\(pins\s)([^)]*)\)')


def _unq(n):
    return n[1:-1] if n.startswith('"') else n


def limit_nets(text, keep):
    cnt = {"nets": 0, "kept": 0, "pins_left": 0}

    def sub(m):
        cnt["nets"] += 1
        pins = m.group(3).split()
        if _unq(m.group(2)) in keep:
            cnt["kept"] += 1
            cnt["pins_left"] += len(pins)
            return m.group(0)
        return m.group(1) + (pins[0] if pins else "") + ")"
    out = _NET.sub(sub, text)
    return out, cnt
