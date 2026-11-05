"""E369 step 3 report from runs/builder/e369/s3_scores.json."""
import json
from pathlib import Path

R = Path("/home/advait/pcb-sandbox/runs/builder/e369")
S = json.loads((R / "s3_scores.json").read_text())
boards = {}
for k, (kept, laid, own) in S.items():
    b, v = k.split("|")
    boards.setdefault(b, {})[int(v)] = (kept, laid, own)


def rank(xs):
    o = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and xs[o[j + 1]] == xs[o[i]]:
            j += 1
        for t in range(i, j + 1):
            r[o[t]] = (i + j) / 2
        i = j + 1
    return r


def spear(a, b):
    ra, rb = rank(a), rank(b)
    n = len(a)
    ma, mb = sum(ra) / n, sum(rb) / n
    sa = sum((x - ma) ** 2 for x in ra) ** .5
    sb = sum((x - mb) ** 2 for x in rb) ** .5
    return sum((x - ma) * (y - mb) for x, y in zip(ra, rb)) / (sa * sb) if sa * sb else float("nan")


def pick(d, idx):
    best = 0
    for v in sorted(d):
        if d[v][idx] > d[best][idx] + 1e-9:
            best = v
    return best


lines = ["# E369 step 3: pick by own_sbs (offline, informational)", "",
         "| board | n | default kept | oracle kept | pick own_sbs kept (var) | pick laid kept (var) | rho(own,kept) | rho(laid,kept) |",
         "|---|---|---|---|---|---|---|---|"]
wins, worst = 0, 0.0
for b, d in sorted(boards.items()):
    kept = [d[v][0] for v in sorted(d)]
    own = [d[v][2] for v in sorted(d)]
    laid = [d[v][1] for v in sorted(d)]
    pk, pl = pick(d, 2), pick(d, 1)
    dk = d[0][0]
    ok = d[pk][0]
    gain = ok / dk - 1 if dk else 0
    wins += gain >= 0.05
    worst = min(worst, gain)
    lines.append("| %s | %d | %.1f | %.1f | %.1f (V%d, %+.1f%%) | %.1f (V%d) | %.2f | %.2f |" % (
        b[:34], len(d), dk, max(kept), ok, pk, gain * 100, d[pl][0], pl, spear(own, kept), spear(laid, kept)))
gate = wins >= 3 and worst >= -0.02
lines += ["", "Gate: pick-by-own_sbs >= default +5%% on %d of %d boards (need 3); worst vs default %+.1f%% (floor -2%%): %s" % (
    wins, len(boards), worst * 100, "PASS" if gate else "FAIL")]
(R / "s3.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
