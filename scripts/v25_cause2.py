"""pcb-qckl item 1b: where does width 0.2498 first appear? Counts path widths (raw units) in the stored DSN/SES files."""
import re
import sys
from collections import Counter
from pathlib import Path

W = Path("runs/builder/v25-trial/wavegen_wavegen-alt") / (sys.argv[1] if len(sys.argv) > 1 else "on") / "fr-work"
for f in ("board.dsn", "board.ses", "board-starved.ses", "p2-0.dsn", "p2-0.ses", "p2-0-starved.ses"):
    p = W / f
    if not p.exists():
        continue
    t = p.read_text()
    c = Counter()
    if f.endswith(".dsn"):
        for m in re.finditer(r"\(wire\s*\(path\s+\S+\s+(\d+)", t):
            c[m.group(1)] += 1
        rules = Counter(re.findall(r"\(rule\s*\(width\s+(\d+)", t))
        print(f, "wires", dict(c.most_common(5)), "class rules", dict(rules.most_common(5)))
    else:
        for m in re.finditer(r"\(wire\s*\(path\s+\S+\s+(\d+)", t):
            c[m.group(1)] += 1
        print(f, "wires", dict(c.most_common(5)))
