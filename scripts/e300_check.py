"""E300 self-check: copper/zone content of every saved placed variant vs the input board, per place-v2 board."""
import json
import re
from pathlib import Path

R = Path("runs/eval/joint-search-v8-place-v2-rs2-e14-pin40-r1/place-v2-rs2")


def blocks(path, tag):
    s = Path(path).read_text()
    out = []
    for m in re.finditer(r"\(%s\s" % tag, s):
        i, d = m.start(), 0
        for j in range(i, len(s)):
            if s[j] == "(":
                d += 1
            elif s[j] == ")":
                d -= 1
                if d == 0:
                    out.append(s[i:j + 1])
                    break
    return sorted(out)


def sig(p):
    return [blocks(p, t) for t in ("segment", "via", "arc", "zone")]


bad, n, nv = [], 0, 0
for b in sorted(R.iterdir()):
    inp = b / "place" / "input.kicad_pcb"
    w = b / "place" / "placed.lp-work"
    if not inp.is_file() or not w.is_dir():
        continue
    n += 1
    si = sig(inp)
    for v in w.glob("*/placed.kicad_pcb"):
        nv += 1
        if sig(v) != si:
            bad.append("%s/%s" % (b.name, v.parent.name))
print(json.dumps({"boards": n, "variants": nv, "differ": len(bad), "examples": bad[:5]}))
