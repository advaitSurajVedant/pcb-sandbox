import re
from pathlib import Path
R = Path("router/fr_keepout")
def sub(f, old, new, cnt=1):
    p = R / f; t = p.read_text()
    assert t.count(old) == cnt, (f, old[:40], t.count(old))
    p.write_text(t.replace(old, new))

# shares.py
sub("shares.py", "ENABLED = False\n", "ENABLED = False\nWINDOW = False        # E102 (v50): loops stop when no connection was made in the last WINDOW_S\nWINDOW_S = 60.0\nMIN_WINDOW_S = 60.0\nWINDOW_FRAC = 0.02\n")
sub("shares.py", "def apply(budget_s: float) -> dict:\n    global ENABLED\n    ENABLED = True\n",
 '''def stalled(t_gain: float) -> bool:
    """E102: True when window mode is on and nothing was connected since t_gain (a time.monotonic() value)."""
    import time
    return WINDOW and time.monotonic() - t_gain > WINDOW_S


def apply_window(budget_s: float) -> dict:
    """E102 (v50): per-item limits stay at v40's seconds; every repair loop runs while it connected something in its
    last max(60 s, 2 % of the budget)."""
    global ENABLED, WINDOW, WINDOW_S
    ENABLED, WINDOW = True, True
    WINDOW_S = max(MIN_WINDOW_S, WINDOW_FRAC * budget_s)
    reroute.PROGRESS_LOOP = fallback.PROGRESS_LOOP = ripup.PROGRESS_LOOP = True
    return {"window_s": round(WINDOW_S, 1)}


def apply(budget_s: float) -> dict:
    global ENABLED
    ENABLED = True
''')

# reroute
sub("reroute.py", "    stall = 0\n    if PROGRESS_LOOP and rounds == MAX_ROUNDS:",
    "    stall = 0\n    t_gain = time.monotonic()\n    if PROGRESS_LOOP and rounds == MAX_ROUNDS:")
sub("reroute.py", "            stall = 0\n        else:\n            stall += 1\n            if PROGRESS_LOOP and stall >= 2:",
    "            stall = 0\n            t_gain = time.monotonic()\n        else:\n            stall += 1\n            if _stalled(t_gain):\n                info[\"stopped\"] = \"no progress (window)\"\n                break\n            if PROGRESS_LOOP and not _window() and stall >= 2:")
# fallback
sub("fallback.py", "    gains: list = []  # accepted count of each batch so far\n    while todo and (info[\"tried\"] < MAX_TRIES or (PROGRESS_LOOP and any(gains[-2:]))) and not state[\"stop\"]:\n",
    "    gains: list = []  # accepted count of each batch so far\n    t_gain = time.monotonic()\n    while todo and (info[\"tried\"] < MAX_TRIES or (PROGRESS_LOOP and any(gains[-2:]))\n                    or (_window() and not _stalled(t_gain))) and not state[\"stop\"]:\n        if _stalled(t_gain):\n            info[\"stopped\"] = \"no progress (window)\"\n            break\n")
sub("fallback.py", "        gains.append(len(acc))\n", "        gains.append(len(acc))\n        if acc:\n            t_gain = time.monotonic()\n")
# ripup
sub("ripup.py", "def _recent_kept(info: dict) -> bool:\n", '''def _more(info: dict, seen: set, max_targets: int, reset: bool = False) -> bool:
    """Loop condition: v40's target count; E099 progress; E102 window (kept something in the last WINDOW_S)."""
    from router.fr_keepout import shares
    if shares.WINDOW:
        now = time.monotonic()
        if reset or "_tg" not in info or info["kept"] != info.get("_k"):
            info["_k"], info["_tg"] = info["kept"], now
        return now - info["_tg"] <= shares.WINDOW_S
    return len(seen) < max_targets or (PROGRESS_LOOP and _recent_kept(info))


def _recent_kept(info: dict) -> bool:
''')
sub("ripup.py", "while best[1] > 0 and (len(seen) < max_targets or (PROGRESS_LOOP and _recent_kept(info))) and deadline", "while best[1] > 0 and _more(info, seen, max_targets) and deadline", 2)
# pour
sub("pour.py", "    for net in open_nets(cur[0]):\n        info[\"nets\"].append(net)\n",
    "    t_gain = clock()\n    for net in open_nets(cur[0]):\n        if _stalled(t_gain, clock):\n            info[\"stopped\"] = \"no progress (window)\"\n            break\n        info[\"nets\"].append(net)\n")
sub("pour.py", "                info[\"kept\"].append(f\"{net}@{lay}\")\n", "                info[\"kept\"].append(f\"{net}@{lay}\")\n                t_gain = clock()\n")

HELP = """

def _window() -> bool:
    from router.fr_keepout import shares
    return shares.WINDOW


def _stalled(t_gain, clock=time.monotonic) -> bool:
    from router.fr_keepout import shares
    return shares.WINDOW and clock() - t_gain > shares.WINDOW_S

"""
for f, anchor in (("reroute.py", "\nMIN_S"), ("fallback.py", "\nMIN_S"), ("pour.py", "\nRESERVE_S")):
    pth = R / f; tx = pth.read_text(); i = tx.index(anchor)
    pth.write_text(tx[:i] + HELP + tx[i:])
