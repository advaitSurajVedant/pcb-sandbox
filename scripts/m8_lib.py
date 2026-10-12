"""pcb-vhyw helpers: u(t) from a freerouting log, early class, word A, word B (informational measure)."""
import re
from datetime import datetime

T_LIST = (30, 60, 90, 120)
_TS = re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\.\d+)")
_PASS = re.compile(r"Auto-routing pass #(\d+).*\((\d+) unrouted and (\d+) violations\)")


def _t(line):
    m = _TS.match(line)
    return datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S.%f").timestamp() if m else None


def parse_log(lines):
    """-> (passes, ) list of (seconds after the start line when the pass line was logged, unrouted U).
    None when there is no start line."""
    t0 = None
    out = []
    for ln in lines:
        if t0 is None:
            if "Auto-routing stage started" in ln:
                t0 = _t(ln)
            continue
        m = _PASS.search(ln)
        if m:
            t = _t(ln)
            if t is not None:
                out.append((t - t0, int(m.group(2))))
    return None if t0 is None else out


def u_at(passes, t):
    """U of the last pass that ended at or before t seconds after the start; None when no pass ended by t...
    A route that has no pass by t has no reading (None)."""
    v = None
    for s, u in passes:
        if s <= t:
            v = u
    return v


def early_class(i_vals, s_vals):
    """HOLDS = both I values below both S values; REVERSED = both S below both I; else OVERLAP; OUT if a value is missing."""
    if len(i_vals) < 2 or len(s_vals) < 2 or None in i_vals or None in s_vals:
        return "OUT"
    if max(i_vals) < min(s_vals):
        return "HOLDS"
    if min(i_vals) > max(s_vals):
        return "REVERSED"
    return "OVERLAP"


def word_a(final, early_by_t):
    """final: {board: class}; early_by_t: {t: {board: class}}. Returns (word, t_star, agree_by_t, reversed_by_t)."""
    hb = [b for b, c in final.items() if c == "HOLDS"]
    agree, rev = {}, {}
    for t in sorted(early_by_t):
        e = early_by_t[t]
        agree[t] = sum(1 for b in hb if e.get(b) == "HOLDS")
        rev[t] = sum(1 for b in final if e.get(b) == "REVERSED")
    for t in sorted(early_by_t):
        if agree[t] >= 5 and rev[t] == 0:
            return "EARLY-RANKS", t, agree, rev
    if any(a >= 4 for a in agree.values()):
        return "EARLY-LEANS", None, agree, rev
    return "NOT-EARLY", None, agree, rev


def xclass(x_vals, i_vals):
    """X-HOLDS = both X below both I; X-REVERSED = both I below both X; else OVERLAP; OUT without 2 + 2 values."""
    if len(x_vals) < 2 or len(i_vals) < 2:
        return "OUT"
    if max(x_vals) < min(i_vals):
        return "X-HOLDS"
    if min(x_vals) > max(i_vals):
        return "X-REVERSED"
    return "OVERLAP"


def word_b(classes):
    """classes: per-board class strings. Returns (word, n, xh, xr, ov)."""
    n = sum(1 for c in classes if c != "OUT")
    xh = sum(1 for c in classes if c == "X-HOLDS")
    xr = sum(1 for c in classes if c == "X-REVERSED")
    ov = sum(1 for c in classes if c == "OVERLAP")
    if n < 5:
        return "NOT MEASURED", n, xh, xr, ov
    if xh >= 4:
        w = "MARGIN-ROOM"
    elif xh in (2, 3) and xr >= 2:
        w = "BY-BOARD"
    elif xh == 3 and xr <= 1:
        w = "MARGIN-LEAN"
    else:
        w = "NO-ROOM"
    return w, n, xh, xr, ov
