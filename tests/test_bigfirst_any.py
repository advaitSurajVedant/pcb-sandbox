"""E594: any-board big-part generator. Synthetic chain test + the bobc gate (C008 poses reproduced blind)."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.place import bigfirst_any as G  # noqa: E402


def part(ref, nets, box=(-5, -5, 5, 5), n_extra=0):
    pads = [[n, 0.0, 0.0] for n in nets] + [["x%s_%d" % (ref, i), 0.0, 0.0] for i in range(n_extra)]
    v = [{"box": list(box), "pads": pads}]
    for k in range(1, 4):
        v.append({"box": list(box), "pads": pads})
    return {"ref": ref, "free": True, "rot0": 0.0, "var": v, "pads": pads, "x": 0, "y": 0}


def synthetic(n_units=4):
    """hub Hk and sats Sk_1, Sk_2 share 10 nets (3 pads each); neighbouring hubs share one link net. File order is
    scrambled; the chain must still run H1-H2-...-Hn (or reversed)."""
    parts = []
    for k in range(1, n_units + 1):
        own = ["u%d_%d" % (k, i) for i in range(10)]
        links = (["link%d" % (k - 1)] if k > 1 else []) + (["link%d" % k] if k < n_units else [])
        parts.append(part("H%d" % k, own + links, (-3, -3, 3, 3), 12 - 10 - len(links)))   # same footprint: 12 pads
        for s in (1, 2):
            parts.append(part("S%d_%d" % (k, s), own, (-6, -2, 6, 2)))
    parts.append({"ref": "J1", "free": False, "pads": [["link1", 0.0, 0.0]], "x": 0, "y": 0, "rot0": 0.0, "var": []})
    parts = parts[::-1]
    return {"area": [[[0, 0], [100, 0], [100, 80], [0, 80]]], "parts": parts, "edge_clr": 0.3}


def test_chain_groups_units_and_order():
    d = synthetic()
    ch = G.chain(d)
    assert [u["hub"] for u in ch["units"]] in (["H1", "H2", "H3", "H4"], ["H4", "H3", "H2", "H1"])
    for u in ch["units"]:
        k = u["hub"][1:]
        assert sorted(u["sats"]) == ["S%s_1" % k, "S%s_2" % k]


def test_rows_candidates_include_both_spacings_and_snap():
    d = synthetic()
    cs = G.candidates_any(d)
    seps = {c["params"]["sep"] for c in cs}
    assert seps == {4.0, 8.0}
    for c in cs[:20]:
        for x, y, rot in c["poses"].values():
            assert abs(x * 2 - round(x * 2)) < 1e-9 and abs(y * 2 - round(y * 2)) < 1e-9


V10 = ROOT / "runs/eval/joint-search-v10-place-v2-rs2-e14-pin74-r1/place-v2-rs2/bobc_matrix_clock/place"
C008 = ROOT / "runs/e591/arms/bobc_matrix_clock/C008-state0/input.kicad_pcb"


@pytest.mark.skipif(not (V10.exists() and C008.exists()), reason="bobc run data not present")
def test_bobc_gate_contains_c008():
    from router import e589_launch as L
    from router.place import pcb_ops
    d = pcb_ops.dump(str(V10 / "input.kicad_pcb"), str(V10 / "fixed.json"))
    ref = L.poses(C008.read_text())
    ch = G.chain(d)
    assert len(ch["big"]) == 15 and len(ch["units"]) == 5
    ok = False
    for c in G.candidates_any(d):
        if all(abs(x - ref[r][0]) <= 0.5 and abs(y - ref[r][1]) <= 0.5 and abs((rot - ref[r][2] + 180) % 360 - 180) < 1e-6
               for r, (x, y, rot) in c["poses"].items()):
            ok = True
            break
    assert ok
