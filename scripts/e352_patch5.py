f = 'router/fr_keepout/lane_ribbon_lay.py'
s = open(f).read()
old = "bls.append(binary_dilation(Dm, structure=_FOOT[fk])[oy::5, ox::5])"
assert s.count(old) == 2
s = s.replace(old, "bls.append(_line_dil(Dm, _FOOT[fk], fk)[oy::5, ox::5])")
helper = '''
_LD = {}


def _shift(A, dy, dx):
    """A moved by (dy, dx), zero fill."""
    R = np.zeros_like(A)
    h, w = A.shape
    if abs(dy) >= h or abs(dx) >= w:
        return R
    R[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] = A[max(-dy, 0):h + min(-dy, 0), max(-dx, 0):w + min(-dx, 0)]
    return R


def _line_dil(Dm, ft, fk):
    """binary_dilation by a one-cell-wide lattice line, by doubling shifts (log n ORs) instead of scipy's n-point structure."""
    if fk not in _LD:
        ys, xs = np.nonzero(ft)
        K = ft.shape[0] // 2
        offs = sorted(zip((ys - K).tolist(), (xs - K).tolist()))
        info = None
        if len(offs) >= 2:
            a = (offs[1][0] - offs[0][0], offs[1][1] - offs[0][1])
            if max(abs(a[0]), abs(a[1])) == 1 and all((offs[i + 1][0] - offs[i][0], offs[i + 1][1] - offs[i][1]) == a for i in range(len(offs) - 1)):
                info = (offs[0], a, len(offs))
        elif len(offs) == 1:
            info = (offs[0], (0, 1), 1)
        _LD[fk] = info
    info = _LD[fk]
    if info is None:
        return binary_dilation(Dm, structure=ft)
    (y0, x0), (ay, ax), n = info
    cur = _shift(Dm, y0, x0)
    cov = 1
    while cov < n:
        st = min(cov, n - cov)
        cur = cur | _shift(cur, st * ay, st * ax)
        cov += st
    return cur
'''
i = s.index("\ndef search(")
s = s[:i] + helper + s[i:]
open(f, 'w').write(s)
