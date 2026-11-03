p = 'router/fr_keepout/lane_ribbon_lay.py'
s = open(p).read()
a = s.index('            dpa = [[tuple(u[0]), tuple(u[1])] for u in uw]')
b = s.index('            else:   # the whole group does not fit on one layer')
s = s[:a] + '''            dpa = [[tuple(u[0]), tuple(u[1])] for u in uw]
            if False:
                pass
''' + s[b:]
s = s.replace('                            if valid([cand], layer, skip, w, clr, acc2):',
              '                            if valid([cand], layer, {uw[k][2].GetNetCode()}, w, clr, acc2) and edge_ok(cand):', 1)
s = s.replace('    new = []\n    for g in order:', '''    def edge_ok(pl):
        for x, y in _dense(pl):
            i, j = ridx(x, y)
            if not (0 <= i < H and 0 <= j < W) or edge[i, j]:
                return False
        return True
    new = []
    for g in order:''', 1)
open(p, 'w').write(s)
