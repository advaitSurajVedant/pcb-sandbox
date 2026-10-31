"""E276 (--forced-start): DSN edit. Each ribbon net loses its narrow pad and gets a one-pad stand-in at the ribbon end.
DSN units are um with y up (KiCad mm, y down)."""
from __future__ import annotations

import re


def apply(text: str, sts: list) -> tuple[str, int]:
    by_net: dict[str, list] = {}
    by_ps: dict[str, list] = {}
    for n, st in enumerate(sts, 1):
        w = int(st["w"] * 1000)
        ps = "RibStand_%s_%d" % (st["layer"][0], w)
        by_net.setdefault(st["net"], []).append((st["pin"], "RS%d-1" % n))
        by_ps.setdefault(ps, []).append((n, st["x"] * 1000, -st["y"] * 1000))
    cnt = 0
    for net, lst in by_net.items():
        m = re.search(r'\(net "?' + re.escape(net) + r'"?\s*\(pins ([^)]*)\)', text)
        if not m:
            continue
        pins = m.group(1).split()
        for old, new in lst:
            if old in pins:
                pins.remove(old)
            pins.append(new)
            cnt += 1
        text = text[:m.start(1)] + " ".join(pins) + text[m.end(1):]
    lib, plc = "", ""
    for ps, items in by_ps.items():
        w = int(ps.rsplit("_", 1)[1])
        lay = "F.Cu" if ps.split("_")[1] == "F" else "B.Cu"
        lib += "    (image %s\n      (pin %s 1 0 0)\n    )\n" % (ps, ps)
        lib += "    (padstack %s\n      (shape (circle %s %d))\n      (attach off)\n    )\n" % (ps, lay, w)
        plc += "    (component %s\n" % ps
        for n, x, y in items:
            plc += "      (place RS%d %.1f %.1f front 0)\n" % (n, x, y)
        plc += "    )\n"
    text = text.replace("  (placement\n", "  (placement\n" + plc, 1)
    text = text.replace("  (library\n", "  (library\n" + lib, 1)
    return text, cnt


def strip_ses(ses_text: str) -> str:
    """The SES lists the stand-in components in its placement; the board has none, so KiCad's import would fail."""
    return re.sub(r'\(component "?RibStand_[^\s")]*"?\s*(?:\(place [^)]*\)\s*)+\)\s*', "", ses_text)
