p = "router/learn/viaspot/train.py"
s = open(p).read()
i = s.index("def feats")
j = s.index("def patches")
new = '''def feats(m, cells_yx):
    """Per-cell scalar inputs: offsets to pads a and b (mm/10: dx, dy, dist), pad layer bits, layer count."""
    g, (oy, ox) = m["pitch"], m["origin"]
    px = m["gx0"] + (cells_yx[:, 1].astype(np.float32) + ox) * g
    py = m["gy0"] + (cells_yx[:, 0].astype(np.float32) + oy) * g
    f = np.zeros((len(px), NF), np.float32)
    for j, p in enumerate((m["a"], m["b"])):
        dx, dy = (p[0] - px) / 10, (p[1] - py) / 10
        f[:, 3 * j], f[:, 3 * j + 1], f[:, 3 * j + 2] = dx, dy, np.hypot(dx, dy)
    for L in range(4):
        f[:, 6 + L] = ((m["la"] >> L) & 1) + 2 * ((m["lb"] >> L) & 1)
    f[:, 10] = m["nl"] / 4
    return f


'''
s = s[:i] + new + s[j:]
s = s.replace("NF = 4 + 4 + 4 + 1   # pad a offset (dx, dy, dist), pad b offset, la bits, lb bits, nl",
              "NF = 11   # pad a offset (dx, dy, dist), pad b offset, per layer (pad a bit + 2 x pad b bit), layer count")
s = s.replace("np.minimum(f_all[:, 2], f_all[:, 6])", "np.minimum(f_all[:, 2], f_all[:, 5])")
open(p, "w").write(s)
