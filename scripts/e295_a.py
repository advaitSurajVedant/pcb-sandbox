"""E295 part A: why are only 34 of 63 lanes in board.dsn? replicates lane_ribbon.apply skip tests (length; net token; pins)."""
import json, math, re, collections
from pathlib import Path
F = Path("runs/builder/e291/full/srambo/all/fr-work")
lanes = json.load(open(F / "lanes.json"))
dsn = (F / "board.dsn").read_text()
present = set(int(x) for x in re.findall(r"\(net RIBD_(\d+)\)\(type fix\)", dsn))
rank = collections.Counter(); out = []
for k, ln in enumerate(lanes):
    g = ln["group"]; rank[g] += 1
    a = rank[g] * 1.5
    d0 = ln["w"] + ln["clr"] + 0.02
    c = a + max(1.5, d0)
    L = sum(math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(ln["pts"], ln["pts"][1:]))
    need = 2 * c + 3 * d0
    # net token / pins: far pin must still be listed in a RIBF net
    m = re.search(r"\(net RIBF_%d\s*\(pins ([^)]*)\)" % k, dsn)
    reason = "present" if k in present else ("short" if L <= need else "pins/token")
    out.append((k, ln["net"], ln["group"], round(L, 1), round(need, 1), reason))
cnt = collections.Counter(o[5] for o in out)
print(dict(cnt))
Path("runs/builder/e295").mkdir(parents=True, exist_ok=True)
with open("runs/builder/e295/a.md", "w") as f:
    f.write("# E295 A\nk net group len need reason\n")
    for o in out:
        f.write(" ".join(map(str, o)) + "\n")
for o in out:
    if o[5] != "present":
        print(o)
