"""E360: keep the straight lanes of a bundle's not-yet-laid wires free while a wire is searched, and lay a bundle's wires
from the ribbon's outer edges inward. Pure numpy; E360_RESERVE=1 turns it on (unset: nothing here is called)."""
import math
import numpy as np


def outer_in(order):
    """[0..n-1] in pin order -> 0, n-1, 1, n-2, ... (both outer edges first, the middle last)."""
    out, lo, hi = [], 0, len(order) - 1
    while lo <= hi:
        out.append(order[lo]); lo += 1
        if lo <= hi:
            out.append(order[hi]); hi -= 1
    return out


def lane_cells(P, Q, G, ridx, skip_mm=1.5):
    """Grid cells (ii, jj arrays) of the straight lane pin P -> pin Q, without the first/last skip_mm (the pin fan-out)."""
    L = math.hypot(Q[0] - P[0], Q[1] - P[1])
    if L <= 2 * skip_mm:
        return np.zeros(0, int), np.zeros(0, int)
    m = max(2, int(L / (G / 2)))
    ts = [q / m for q in range(m + 1) if skip_mm <= L * q / m <= L - skip_mm]
    ij = {ridx(P[0] + (Q[0] - P[0]) * t, P[1] + (Q[1] - P[1]) * t) for t in ts}
    a = np.array(sorted(ij), int).reshape(-1, 2)
    return a[:, 0], a[:, 1]


def reserved_window(lanes, win, hq):
    """lanes: iterable of (ii, jj); win (i0, i1, j0, j1) -> bool mask of the window, lanes dilated by hq cells."""
    i0, i1, j0, j1 = win
    m = np.zeros((i1 - i0, j1 - j0), bool)
    for ii, jj in lanes:
        k = (ii >= i0) & (ii < i1) & (jj >= j0) & (jj < j1)
        m[ii[k] - i0, jj[k] - j0] = True
    if m.any() and hq > 0:
        for ax in (0, 1):   # square dilation by hq cells, separable, numpy only
            o = m.copy()
            for d in range(1, hq + 1):
                if ax == 0:
                    o[d:] |= m[:-d]; o[:-d] |= m[d:]
                else:
                    o[:, d:] |= m[:, :-d]; o[:, :-d] |= m[:, d:]
            m = o
    return m
