"""E094 step 1 (4): dev-v2 boards by Freerouting's first-run item count (v48 r1 logs)."""
import glob, re
rows = []
for f in glob.glob("runs/eval/fr-keepout@v48-e12-r1/dev-v2-rs2/*/s0/fr-work/freerouting.log"):
    m = re.search(r"for (\d+) unrouted items", open(f, errors="replace").read())
    if m:
        rows.append((int(m.group(1)), f.split("/")[4]))
rows.sort(reverse=True)
print(len(rows), "boards;", rows[:8])
