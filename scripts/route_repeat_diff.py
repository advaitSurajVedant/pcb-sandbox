"""pcb-r6xi: how do the two pre_fallback boards differ? (line-set diff, prints <= 20 lines)"""
import re
import sys
from collections import Counter
from pathlib import Path

B = Path(__file__).resolve().parents[1] / "runs/builder/route-repeat"
a = (B / "rx1/keep/pre_fallback.kicad_pcb").read_text().splitlines()
b = (B / "rx2/keep/pre_fallback.kicad_pcb").read_text().splitlines()
print("lines", len(a), len(b))
uu = re.compile(r"\(uuid [^)]*\)|\(tstamp [^)]*\)")
na = [uu.sub("", x).strip() for x in a]
nb = [uu.sub("", x).strip() for x in b]
ca, cb = Counter(na), Counter(nb)
da, db = ca - cb, cb - ca
print("only1", sum(da.values()), "only2", sum(db.values()), "same-ignoring-uuid", na == nb)
kinds = Counter(x.split()[0] for x in da.elements())
print("kinds only1", dict(kinds))
for x in list(da.elements())[:5]:
    print("1>", x[:110])
for x in list(db.elements())[:5]:
    print("2>", x[:110])
raw = Counter(a) - Counter(b)
print("raw-only1", sum(raw.values()))
