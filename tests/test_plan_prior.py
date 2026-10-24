from router.plan.traffic import plan


def _model():
    pad = lambda x, y, ref: dict(rect=[x - .3, y - .3, x + .3, y + .3], layers=[0], net="n", ref=ref, x=x, y=y)  # noqa: E731
    a, b = pad(2, 5, "A"), pad(18, 5, "B")
    return dict(bbox=[0, 0, 20, 10], w=0.2, clr=0.2, via_d=0.6, pads=[a, b], areas=[],
                conns=[dict(net="n", a=a, b=b)], zone_nets=[], tracks=0)


def test_prior_default_off_and_steers():
    m = _model()
    base = plan(m, 5.0)
    assert all("pen" not in c for c in base["chunks"])
    W, H = base["grid"]["W"], base["grid"]["H"]
    N = W * H
    # penalty on every tile of layer 0 except none on layer 1: path must switch to layer 1 (via edges appear)
    pen = dict(L=[50.0] * N + [0.0] * N, V=[0.0] * N)
    p = plan(m, 5.0, prior=lambda m_, g_, ch_: [pen for _ in ch_])
    assert p["paths"][0] is not None
    assert any(t == "V" for t, _ in p["paths"][0])
    assert not any(t == "V" for t, _ in base["paths"][0])
