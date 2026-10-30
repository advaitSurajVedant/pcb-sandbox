import json

p = json.load(open("runs/builder/e210/profile_stages.json"))
sp = {"Aleste": 7.8 / 2.3, "ExG": 2.4 / 1.0, "P8000": 3.85 / 1.55}
rows = ["| board | total s | Freerouting s (reroute+retry+last_pass) | fallback s old | speedup | fallback s GRID_FAST | own code left, share of total |",
        "|---|---|---|---|---|---|---|"]
mx = 0
for b, d in p.items():
    s = dict(d["stages"])
    fr = s["reroute"] + s["retry"] + s["last_pass"]
    fb = s["fallback"]
    k = next((v for n, v in sp.items() if n in b), 2.8)
    new = fb / k
    sh = new / d["total_s"] * 100
    mx = max(mx, sh)
    note = "" if k != 2.8 else " (assumed)"
    rows.append("| %s | %.0f | %.0f (%.0f%%) | %.0f | %.1fx%s | %.0f | %.1f%% |" % (b[8:30], d["total_s"], fr, fr / d["total_s"] * 100, fb, k, note, new, sh))
head = ("# E210 step 7: answer (informational)\n\n"
        "Replay of 4 open connections each on Aleste and ExG (old vs GRID_FAST=1, grid-legal on): expanded counts, ok flags and output "
        "hashes identical on all 8; per-call wall Aleste 7.6-8.0 -> 2.2-2.5 s (3.4x), ExG 2.4 -> 1.0 s (2.4x). Karabas and P8000 earlier "
        "(astar.md): identical. (First run crashed in the bench only: it lacked the grid-legal argument fallback passes; fixed in the script.)\n"
        "P8000 speedup taken as ~2.5x from step 6; 74Logic/wavegen assumed 2.8x.\n\n")
tail = ("\n\nCalls:\n1. GRID_FAST identical on all 4 boards (karabas, P8000, Aleste, ExG): yes.\n"
        "2. C++: the largest share of own fallback code left is %.1f%% of a board's total (under 10%%): no, Freerouting is the bulk "
        "of the time on the big boards. No g++ RFC.\n"
        "The default flip (GRID_FAST=1 in fallback.py) goes with the next registered version, not now (shared code under scored v40).\n" % mx)
open("runs/builder/e210/answer.md", "w").write(head + "\n".join(rows) + tail)
print("\n".join(rows))
print(tail)
