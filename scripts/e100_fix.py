"""E100 step 3: direct and probe passes try the designer's layer first when PCB_E100_ORACLE_LAYER=1 (default unchanged)."""
p = "router/bundle_core/draw.py"
s = open(p).read()
s = s.replace('''            for layer in ("F.Cu", "B.Cu"):
                if not (L._pad_on_layer(ck, a, layer)''', '''            for layer in _layer_order(c["net"]):
                if not (L._pad_on_layer(ck, a, layer)''', 1)
s = s.replace('''    for layer in ("F.Cu", "B.Cu"):
        if L._pad_on_layer(ck, a, layer) and L._pad_on_layer(ck, b, layer):
            poly = stubs.stub(ck, ix, layer, c["net"], a, b, (a, b), step=ck.w + ck.c, max_exp=12000, confine=confine)''', '''    for layer in _layer_order(c["net"]):
        if L._pad_on_layer(ck, a, layer) and L._pad_on_layer(ck, b, layer):
            poly = stubs.stub(ck, ix, layer, c["net"], a, b, (a, b), step=ck.w + ck.c, max_exp=12000, confine=confine)''', 1)
s += '''

_OL = {}


def _layer_order(net):
    """('F.Cu', 'B.Cu'), or with PCB_E100_ORACLE_LAYER=1 the designer's layer for the net first (E100, default off)."""
    from . import corridor
    if not (corridor.ORACLE and corridor.SRC["path"]):
        return ("F.Cu", "B.Cu")
    if corridor.SRC["path"] not in _OL:
        _OL.clear()
        _OL[corridor.SRC["path"]] = corridor._oracle_layers()
    w = _OL[corridor.SRC["path"]].get(net)
    return ("B.Cu", "F.Cu") if w == "B.Cu" else ("F.Cu", "B.Cu")
'''
open(p, "w").write(s)
