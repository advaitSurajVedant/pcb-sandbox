import re
p = "router/learn/viaspot/train.py"
s = open(p).read()
a = s.index("def patches(")
b = s.index("class Net")
s = s[:a] + '''_AR = None


def prep(crop, dev):
    """Pad the box raster once (outside the board = blocked) and keep it on the device."""
    pad = np.pad(crop, ((0, 0), (PATCH // 2, PATCH // 2), (PATCH // 2, PATCH // 2)), constant_values=1)
    return torch.from_numpy(pad).to(dev)


def patches(padt, cells_yx):
    """(n, CH, PATCH, PATCH) float patches cut by index on the device; cells_yx is a long tensor (n, 2)."""
    global _AR
    if _AR is None or _AR.device != padt.device:
        _AR = torch.arange(PATCH, device=padt.device)
    yy = cells_yx[:, 0, None, None] + _AR[None, :, None]
    xx = cells_yx[:, 1, None, None] + _AR[None, None, :]
    return padt[:, yy, xx].permute(1, 0, 2, 3).float()


def rules(m, cells):
    """Plain-rule scores (lower = better) for every cell: a = distance to the pad line, b = distance to the nearest pad."""
    f = feats(m, cells)
    px = m["gx0"] + (cells[:, 1].astype(np.float64) + m["origin"][1]) * m["pitch"]
    py = m["gy0"] + (cells[:, 0].astype(np.float64) + m["origin"][0]) * m["pitch"]
    (ax, ay), (bx, by) = m["a"], m["b"]
    L = math.hypot(bx - ax, by - ay) or 1e-9
    ra = np.abs(-(px - ax) * (by - ay) / L + (py - ay) * (bx - ax) / L)
    return ra, np.minimum(f[:, 2], f[:, 5])


''' + s[b:]
s = s.replace("import json\n", "import json\nimport math\n", 1)
open(p, "w").write(s)
