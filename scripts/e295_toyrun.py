"""Run the 5 toy cases and classify the result. Writes runs/builder/e295/toy.md."""
import re, subprocess
from pathlib import Path

R = Path("runs/builder/e295/toy")
lines = []
for c in ("none", "xfix", "xprot", "yfix", "yprot"):
    subprocess.run(["python3", "scripts/e295_toy.py", c, str(R / c)], capture_output=True, text=True)
    ses = (R / c / "t.ses").read_text()
    m = re.search(r"\(network_out(.*)\)\s*\)\s*\)\s*$", ses, flags=re.S)
    body = m.group(1) if m else ""
    nets = re.findall(r'\(net\s+("?[^\s")]+"?)(.*?)\n      \)', body, flags=re.S)
    desc = []
    for n, b in nets:
        paths = re.findall(r"\(path\s+(\S+)\s+\d+\s+([-\d\s.]+)\)", b)
        desc.append("%s: %s" % (n, [(l, " ".join(p.split())) for l, p in paths]))
    lines.append("%s -> %s" % (c, "; ".join(desc) or "NO WIRES"))
    print(c, "; ".join(desc)[:300] or "NO WIRES")
(R.parent / "toy_raw.txt").write_text("\n".join(lines))
