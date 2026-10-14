"""pcb-qckl item 1: cause of the reroute stage's thin pieces on wavegen (side on or off).
Writes runs/builder/v25-trial/cause_<side>.tsv; prints <= 20 lines."""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
B = ROOT / "runs/builder/v24-trial/wavegen_wavegen-alt"
side = sys.argv[1] if len(sys.argv) > 1 else "on"
W = B / side / "fr-work"
lim = json.load(open(B / "limits.json"))
TOL = 0.001
Q = chr(34)


def pieces(pcb):
    t = Path(pcb).read_text()
    names = {int(n): s for n, s in re.findall(r"\(net (\d+) " + Q + r"([^" + Q + r"]*)" + Q + r"\)", t)}
    out = []
    for m in re.finditer(r"\((?:segment|arc)\b(.*?)\n\s*\)", t, re.S):
        w = re.search(r"\(width ([\d.]+)\)", m.group(1))
        n = re.search(r"\(net (\d+)\)", m.group(1))
        if w and n:
            out.append((names.get(int(n.group(1)), "?"), float(w.group(1))))
    return out


def thin(pcb):
    c = Counter()
    for net, w in pieces(pcb):
        if w < lim["nets"].get(net, lim["board_min"]) - TOL:
            c[(net, w)] += 1
    return c


def ses_widths(p):
    t = Path(p).read_text()
    res = re.search(r"\(resolution\s+\w+\s+(\d+)", t)
    r = int(res.group(1)) if res else 10
    d = defaultdict(Counter)
    for m in re.finditer(r"\(net\s+(" + Q + r"[^" + Q + r"]*" + Q + r"|\S+)(.*?)(?=\n\s*\(net\s|\Z)", t, re.S):
        for w in re.findall(r"\(wire\s*\(path\s+\S+\s+(\d+)", m.group(2)):
            d[m.group(1).strip(Q)][int(w) / r / 1000] += 1
    return d


rows = []
for stage, f in (("first", "board.kicad_pcb"), ("p2-out", "p2-out-0.kicad_pcb"), ("final", "../routed.kicad_pcb")):
    p = W / f
    if p.exists():
        c = thin(p)
        print(stage, "thin pieces", sum(c.values()), "nets", len({n for n, _ in c}))
        for (net, w), k in sorted(c.items()):
            rows.append((stage, net, w, lim["nets"].get(net, lim["board_min"]), k))
sw = ses_widths(W / "p2-0.ses")
out = ROOT / "runs/builder/v25-trial"
out.mkdir(parents=True, exist_ok=True)
txt = "stage\tnet\tpiece_w_mm\tclass_w_mm\tpieces\n" + "".join("\t".join(map(str, r)) + "\n" for r in rows)
(out / ("cause_" + side + ".tsv")).write_text(txt)
for r in [r for r in rows if r[0] == "final"][:6]:
    print("final", r, "ses_p2 widths", dict(sw.get(r[1], {})))
