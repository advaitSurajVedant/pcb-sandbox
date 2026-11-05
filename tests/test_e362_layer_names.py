from router.fr_keepout import e142_layers as L


def dsn(a, b):
    return ('(pcb x (structure (layer %s (type signal)) (layer %s (type signal))) (network '
            '(net N1 (pins U1-1)) (class default N1 (circuit (use_via v)) (rule (width 0.2)))))' % (a, b))


def test_names():
    assert L.layer_names(dsn("Front", "Back")) == {"F.Cu": "Front", "B.Cu": "Back"}
    assert L.layer_names(dsn('"F.Cu-L1"', "L2.PWR"))["F.Cu"] == '"F.Cu-L1"'
    assert L.layer_names(dsn("F.Cu", "B.Cu")) == {"F.Cu": "F.Cu", "B.Cu": "B.Cu"}


def test_apply_uses_own_names():
    out, st = L.apply(dsn("Front", "Back"), {"N1": "B.Cu"})
    assert "(use_layer Back)" in out and "use_layer F.Cu" not in out and st["nets"] == 1
