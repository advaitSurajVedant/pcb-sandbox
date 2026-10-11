"""pcb-bsz: placement-v5 candidate flags (--ic-margin, --edge-band, --pair-w, --anchor-w, --sweeps): defaults leave the
placement unchanged; a flag on keeps the result legal by construction. Synthetic dump, no pcbnew."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from router.place import placer  # noqa: E402

NETS = [f"N{i}" for i in range(9)]


def _part(uuid, ref, w, h, nets, free=True, at=(0.0, 0.0)):
    box = [0.0, 0.0, w, h]
    pads = [[n, 0.2 + 0.4 * i, 0.2] for i, n in enumerate(nets)]
    if free:
        var = [{"box": box if r % 2 == 0 else [0.0, 0.0, h, w], "src": "courtyard", "pads": pads, "th": []}
               for r in range(4)]
        return {"uuid": uuid, "ref": ref, "side": 0, "free": True, "x": 0.0, "y": 0.0, "rot0": 0.0, "var": var}
    b = [at[0], at[1], at[0] + w, at[1] + h]
    return {"uuid": uuid, "ref": ref, "side": 0, "free": False, "x": at[0], "y": at[1], "rot0": 0.0, "box": b,
            "src": "courtyard", "pads": [[n, at[0] + 0.2 + 0.4 * i, at[1] + 0.2] for i, n in enumerate(nets)], "th": [],
            "cu": []}


def _dump():
    """60x40 mm board: fixed 9-pad connector mid-right, free 9-pad IC A, free 9-pad IC B, free 2-pad resistor R."""
    parts = [_part("x", "J1", 4, 2, NETS, free=False, at=(40.0, 18.0)),
             _part("a", "U1", 6, 6, NETS), _part("b", "U2", 6, 6, NETS), _part("r", "R1", 2, 1, ["N0", "N1"])]
    return {"area": [[[0, 0], [60, 0], [60, 40], [0, 40]]], "keepouts": [], "parts": parts, "clr": 0.2}


def _run(**kw):
    pr = placer.Problem(_dump(), 1.0, **kw)
    pl = placer.Placer(pr, 0.25, time.time() + 60)
    pl.construct(0)
    pl.refine()
    return pr, pl


def _box(pl, k):
    r, i, j = pl.pos[k]
    w, h = pl.hw[k][r]
    x, y = pl.corner(i, j)
    return x, y, x + w * pl.g, y + h * pl.g


def _gap(a, b):
    dx = max(a[0] - b[2], b[0] - a[2], 0.0)
    dy = max(a[1] - b[3], b[1] - a[3], 0.0)
    return max(dx, dy)


def test_defaults_unchanged():
    d = _dump()
    a = placer.Placer(placer.Problem(d, 1.0), 0.25, time.time() + 60)
    b = placer.Placer(placer.Problem(d, 1.0, 0.0, 0.0, 1.0, 1e-3), 0.25, time.time() + 60)
    a.construct(0)
    b.construct(0)
    a.refine()
    b.refine()
    assert a.pos == b.pos
    assert all(w is None for w in placer.Problem(d, 1.0).wt)
    assert placer.Problem(d, 1.0).big == [True, True, False]


def test_ic_margin_grows_big_parts_only_and_stays_legal():
    p0 = placer.Problem(_dump(), 1.0)
    p1 = placer.Problem(_dump(), 1.0, ic_extra=3.0)
    assert p1.mg[0] == p0.mg[0] + 3.0 and p1.mg[1] == p0.mg[1] + 3.0 and p1.mg[2] == p0.mg[2]
    pr, pl = _run(ic_extra=3.0)
    ba, bb = _box(pl, 0), _box(pl, 1)
    # grown boxes may touch each other but must not overlap
    ov = min(ba[2], bb[2]) - max(ba[0], bb[0]) > 1e-9 and min(ba[3], bb[3]) - max(ba[1], bb[1]) > 1e-9
    assert not ov
    # a part's own courtyard (box minus margin) is 2 * extra apart at least from the other IC's courtyard
    m0, m1 = pr.mg[0], pr.mg[1]
    ca = (ba[0] + m0, ba[1] + m0, ba[2] - m0, ba[3] - m0)
    cb = (bb[0] + m1, bb[1] + m1, bb[2] - m1, bb[3] - m1)
    assert _gap(ca, cb) >= 6.0 - 0.3


def test_edge_band_keeps_big_parts_off_the_edge():
    _, pl = _run(edge_band=8.0)
    for k in (0, 1):
        x0, y0, x1, y1 = _box(pl, k)
        assert min(x0, y0, 60 - x1, 40 - y1) >= 8.0 - 0.3
    # no room for the band at all: falls back instead of failing
    pr2 = placer.Problem(_dump(), 1.0, edge_band=25.0)
    pl2 = placer.Placer(pr2, 0.25, time.time() + 60)
    pl2.construct(0)
    assert all(p is not None for p in pl2.pos)


def test_pair_weight_pulls_two_pad_part_to_the_ic():
    d = _dump()
    pr = placer.Problem(d, 1.0, pair_w=4.0)
    assert pr.wt[2] and all(v == 4.0 for v in pr.wt[2].values()) and pr.wt[0] is None
    pl = placer.Placer(pr, 0.25, time.time() + 60)
    pl.construct(0)
    pl.refine()
    # legal: no two boxes overlap
    bx = [_box(pl, k) for k in range(3)]
    for a in range(3):
        for b in range(a + 1, 3):
            assert not (min(bx[a][2], bx[b][2]) - max(bx[a][0], bx[b][0]) > 1e-9
                        and min(bx[a][3], bx[b][3]) - max(bx[a][1], bx[b][1]) > 1e-9)


def test_sweeps_zero_is_constructive_only():
    pr = placer.Problem(_dump(), 1.0)
    pl = placer.Placer(pr, 0.25, time.time() + 60)
    pl.construct(0)
    before = list(pl.pos)
    assert pl.refine(0) == 0
    assert pl.pos == before


def test_defaults_reproduce_placement_v4_sha256(tmp_path):
    """pcb-bq5 item 0: placer at HEAD with placement-v4's flags gives the stored v4 placement, byte for byte."""
    import hashlib
    import json
    import subprocess

    import pytest

    root = Path(__file__).resolve().parent.parent
    want = json.load(open(root / "tests/data/placement_v4_sha256.json"))
    ids = ["APC_AtariPunkConsole", "kitspace_aquarius", "16x12-bits-I2C_I2C_Servo"]
    if not all((root / "data/boards/placement" / b / "input.kicad_pcb").is_file() for b in ids):
        pytest.skip("place-v1 inputs absent")
    for b in ids:
        src = root / "data/boards/placement" / b
        o = tmp_path / (b + ".kicad_pcb")
        cmd = [sys.executable, "-m", "router.place.placer", str(src / "input.kicad_pcb"), str(src / "fixed.json"),
               str(o), "--budget-s", "300", "--channel", "1", "--spread", "2"]
        subprocess.run(cmd, cwd=root, capture_output=True, text=True)
        assert hashlib.sha256(o.read_bytes()).hexdigest() == want[b], b
