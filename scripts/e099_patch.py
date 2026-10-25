import re
from pathlib import Path
def sub(path, old, new, count=1):
    p = Path(path); t = p.read_text()
    assert t.count(old) == count, (path, old, t.count(old))
    p.write_text(t.replace(old, new))
R = "router/fr_keepout/reroute.py"
sub(R, "MAX_FR_S = 120.0  # cap on the second Freerouting run",
    "MAX_FR_S = 120.0  # cap on the second Freerouting run (E099: a share of the budget under --time-shares)\nPROGRESS_LOOP = False  # E099: rounds go on while they lower the score; stop after 2 without gain")
sub(R, "    cur = out\n    for n in range(rounds):\n",
    "    cur = out\n    stall = 0\n    if PROGRESS_LOOP and rounds == MAX_ROUNDS:\n        rounds = 40\n    for n in range(rounds):\n")
sub(R, "            rd[\"accepted\"] = True\n        elif not st[\"deleted\"] and sc2 == best:\n            break\n",
    "            rd[\"accepted\"] = True\n            stall = 0\n        else:\n            stall += 1\n            if PROGRESS_LOOP and stall >= 2:\n                info[\"stopped\"] = \"no progress\"\n                break\n            if not st[\"deleted\"] and sc2 == best:\n                break\n")
F = "router/fr_keepout/fallback.py"
sub(F, "MAX_TRIES = 60      # connections attempted per board",
    "MAX_TRIES = 60      # connections attempted per board (E099 --time-shares: past it, while the last 2 batches gained)\nPROGRESS_LOOP = False")
sub(F, "    while todo and info[\"tried\"] < MAX_TRIES and not state[\"stop\"]:\n",
    "    gains: list = []  # accepted count of each batch so far\n    while todo and (info[\"tried\"] < MAX_TRIES or (PROGRESS_LOOP and any(gains[-2:]))) and not state[\"stop\"]:\n")
sub(F, "        best, acc = accept_batch(batch, evaluate, commit, best)\n",
    "        best, acc = accept_batch(batch, evaluate, commit, best)\n        gains.append(len(acc))\n")
P = "router/fr_keepout/ripup.py"
sub(P, "TRY_S = 90.0", "TRY_S = 90.0\nPROGRESS_LOOP = False  # E099: past max_targets, go on while one of the last 2 targets was kept")
sub(P, "while best[1] > 0 and len(seen) < max_targets and deadline - time.monotonic() > RIP_MIN_S:",
    "while best[1] > 0 and (len(seen) < max_targets or (PROGRESS_LOOP and kept_hist[-2:].count(True) > 0)) and deadline - time.monotonic() > RIP_MIN_S:")
sub(P, "while best[1] > 0 and len(seen) < max_targets and deadline - time.monotonic() > FR_MIN_S:",
    "while best[1] > 0 and (len(seen) < max_targets or (PROGRESS_LOOP and kept_hist[-2:].count(True) > 0)) and deadline - time.monotonic() > FR_MIN_S:")
sub(P, "    seen: set = set()\n", "    seen: set = set()\n    kept_hist: list = []  # per target: was a try kept\n", count=2)
