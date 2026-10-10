"""Placer v1 (router/place/placer.py): rasterizer unit test and an end-to-end legality test on one place-v1 board."""
import json
import os
from pathlib import Path

import sys

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from router.place import pcb_ops, placer  # noqa: E402

R = Path(__file__).resolve().parent.parent
BOARD = R / "data/boards/placement/WordClock_v2.0_WordClock_v2"


def test_even_odd_square_with_hole():
    outer = [[0, 0], [10, 0], [10, 10], [0, 10]]
    hole = [[4, 4], [6, 4], [6, 6], [4, 6]]
    m = placer._even_odd([outer, hole], 0.0, 0.0, 1.0, 10, 10)
    assert m.sum() == 100 - 4
    assert not m[4:6, 4:6].any() and m[0, 0] and m[9, 9]


def test_edge_cells_mark_boundary():
    m = placer._edge_cells([[[1.5, 1.5], [8.5, 1.5], [8.5, 8.5], [1.5, 8.5]]], 0.0, 0.0, 1.0, 10, 10)
    assert m[1, 4] and m[8, 4] and not m[5, 5]


@pytest.mark.skipif(not os.path.exists("/usr/bin/python3") or not BOARD.exists(), reason="needs pcbnew and place-v1")
def test_end_to_end_legal_and_only_free_moved(tmp_path):
    out = tmp_path / "placed.kicad_pcb"
    s = placer.place(str(BOARD / "input.kicad_pcb"), str(BOARD / "fixed.json"), str(out), budget_s=60)
    assert s["ok"] and out.exists() and out.with_suffix(".kicad_pro").exists()
    a = pcb_ops.dump(BOARD / "input.kicad_pcb", BOARD / "fixed.json")
    b = pcb_ops.dump(out, BOARD / "fixed.json")
    assert [p["uuid"] for p in a["parts"]] == [p["uuid"] for p in b["parts"]]
    for pa, pb in zip(a["parts"], b["parts"]):
        assert pa["side"] == pb["side"] and pa["free"] == pb["free"]
        if not pa["free"]:
            assert (pa["x"], pa["y"], pa["rot0"]) == (pb["x"], pb["y"], pb["rot0"])
    # boxes of the placed board: free parts inside the area's bbox and pairwise disjoint from everything
    boxes = []
    for p in b["parts"]:
        if p["free"]:
            rot = int(round(p["rot0"] / 90.0)) % 4
            bx = [p["x"] + p["var"][rot]["box"][0], p["y"] + p["var"][rot]["box"][1],
                  p["x"] + p["var"][rot]["box"][2], p["y"] + p["var"][rot]["box"][3]]
        else:
            bx = p["box"]
        boxes.append((p["free"], p["side"], bx))
    pts = np.array([pt for ring in b["area"] for pt in ring])
    for free, _, bx in boxes:
        if free:
            assert bx[0] >= pts[:, 0].min() and bx[1] >= pts[:, 1].min() and bx[2] <= pts[:, 0].max() and bx[3] <= pts[:, 1].max()
    for i, (fi, si, bi) in enumerate(boxes):
        for fj, sj, bj in boxes[:i]:
            if (fi or fj) and si == sj:
                assert bi[2] <= bj[0] or bj[2] <= bi[0] or bi[3] <= bj[1] or bj[3] <= bi[1]


def test_no_room_summary_is_nonzero_exit(monkeypatch, tmp_path):
    def boom(*a, **k):
        raise placer.NoRoom(json.dumps({"ok": False, "error": "no feasible cell for X"}))

    monkeypatch.setattr(placer, "place", boom)
    assert placer.main(["a", "b", str(tmp_path / "o.kicad_pcb")]) == 3


def test_zero_free_parts_copies_input(tmp_path):
    """pcb-yf8: a board with no free part is written unchanged and the placer succeeds."""
    fx = json.load(open(BOARD / "fixed.json"))
    fx["fixed"] = fx["fixed"] + fx["free"]
    fx["free"] = []
    fj = tmp_path / "fixed.json"
    fj.write_text(json.dumps(fx))
    out = tmp_path / "placed.kicad_pcb"
    s = placer.place(str(BOARD / "input.kicad_pcb"), str(fj), str(out), budget_s=30)
    assert s["ok"] and s["free"] == 0
    assert out.read_bytes() == (BOARD / "input.kicad_pcb").read_bytes()
    assert placer.main([str(BOARD / "input.kicad_pcb"), str(fj), str(tmp_path / "o2.kicad_pcb")]) == 0
