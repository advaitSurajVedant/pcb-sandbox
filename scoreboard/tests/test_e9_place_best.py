"""Made-up rows for scoreboard/tools/e9_place_best.py (pcb-mrxc step 4b): each step of the Best rule."""
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import e9_place_best as pb  # noqa: E402


def row(board, clean, v=None, d=None, p0=True):
    lay = {"version": v or {}, "designer": d or {}}
    return {"board": board, "P0_ok": p0, "tiers": {"clean_pass": clean, "detail": {"layout": lay}}}


def lay(s, w, vs, a):
    return {"side_by_side": s, "wasted_mm2": w, "via_spots": vs, "area_per_join_mm2": a}


def test_more_clean_wins():
    a = [row("x", True, lay(.1, 1, 2, 3)), row("y", False)]
    b = [row("x", True, lay(.1, 1, 2, 3)), row("y", True, lay(.1, 1, 2, 3))]
    w = pb.best(1, 2, pb.paired_layout(a, b), "A", "B")
    assert w["best"] == "B" and w["rule"].startswith("1 ")


def test_p0_fail_is_not_clean():
    assert not pb.is_clean(row("x", True, p0=False))


def test_tie_layout_two_better_none_worse():
    a = [row("x", True, lay(.1, 1, 2, 3)), row("y", True, lay(.1, 1, 2, 3))]
    b = [row("x", True, lay(.2, 0.5, 2, 3)), row("z", True, lay(.9, 0, 0, 0))]
    p = pb.paired_layout(a, b)
    assert p["boards"] == ["x"]  # only the board clean in both counts; z's numbers never enter
    w = pb.best(2, 2, p, "A", "B")
    assert w["best"] == "B" and w["rule"].startswith("2 ")
    assert set(w["layout_better"]["B"]) == {"side_by_side", "wasted_mm2"}


def test_tie_mixed_falls_to_default():
    a = [row("x", True, lay(.1, 1, 2, 3))]
    b = [row("x", True, lay(.2, 0.5, 3, 3))]
    w = pb.best(1, 1, pb.paired_layout(a, b), "A", "B")
    assert w["best"] == "A" and w["rule"].startswith("3 ")


def test_tie_no_common_board_default():
    a = [row("x", True, lay(.1, 1, 2, 3)), row("y", False)]
    b = [row("x", False), row("y", True, lay(.9, 0, 0, 0))]
    w = pb.best(1, 1, pb.paired_layout(a, b), "A", "B")
    assert w["best"] == "A" and "no board clean in both" in w["rule"]


def test_beside_skips_none_and_unclean():
    rows = [row("x", True, lay(.2, 1, None, 4), lay(.4, 2, 1, 2)), row("y", False, lay(9, 9, 9, 9), lay(9, 9, 9, 9))]
    b = pb.beside(rows)
    assert b["side_by_side"] == {"n": 1, "version": .2, "designer": .4}
    assert b["via_spots"]["n"] == 0 and b["via_spots"]["version"] is None


def test_main_checks_sha(tmp_path, monkeypatch):
    monkeypatch.setattr(pb, "ROOT", tmp_path)
    out = {}
    for name, rows in (("A", [row("x", True, lay(.1, 1, 2, 3))]), ("B", [row("x", True, lay(.1, 1, 2, 3))])):
        d = tmp_path / name
        d.mkdir()
        raw = "".join(json.dumps(r) + "\n" for r in rows).encode()
        (d / "rows.jsonl").write_bytes(raw)
        out[name] = {"run": name, "dir": name, "rows_sha256": hashlib.sha256(raw).hexdigest(),
                     "table": {"clean": 1, "bands": {"small": {"clean": 1}}}}
    out["B"]["rows_sha256"] = "0" * 64
    t = tmp_path / "t.json"
    t.write_text(json.dumps({"suite": "s", "runs": list(out.values())}))
    assert pb.main([str(t), str(tmp_path / "o"), "A", "B"]) == 1
    assert not (tmp_path / "o.json").exists()
