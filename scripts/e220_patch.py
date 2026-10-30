import re
p="router/core/ribpath.py"; s=open(p).read()
s=s.replace("skip_a=(0.0, 0.0), skip_b=(0.0, 0.0)):\n    \"\"\"start/end","skip_a=(0.0, 0.0), skip_b=(0.0, 0.0), corr=None):\n    \"\"\"start/end",1)
s=s.replace("            ng = g + STEP[nd] + turn\n","            ng = g + STEP[nd] * (0.3 if (corr is not None and corr[ni, nj]) else 1.0) + turn   # E220: corridor step cost x0.3\n",1)
s=s.replace("class Field:","""def corridor_mask(field, pts, r_mm):
    \"\"\"E220: bool grid, True within r_mm of any of the points (mm)\"\"\"
    m = np.zeros((field.nx, field.ny), bool)
    k = int(math.ceil(r_mm / G))
    for x, y in pts:
        i, j = field.ix(x), field.iy(y)
        m[max(i - k, 0):min(i + k + 1, field.nx), max(j - k, 0):min(j + k + 1, field.ny)] = True
    return m


class Field:""",1)
open(p,"w").write(s)
p="router/core/trunk.py"; s=open(p).read()
s=s.replace("ra + 3.0, rb + 3.0, skip_a=ska, skip_b=skb)","ra + 3.0, rb + 3.0, skip_a=ska, skip_b=skb,\n                           corr=(RP.corridor_mask(FIELD[0], bd[\"corridor\"][lay_try], bd[\"corridor\"][\"r_mm\"]) if bd.get(\"corridor\") and bd[\"corridor\"].get(lay_try) else None))",1)
open(p,"w").write(s)
