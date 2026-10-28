import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("e185_train", Path(__file__).resolve().parents[1] / "scripts/e185_train.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def fake():
    rows, feats = [], {}
    for i in range(12):
        b = f"b{i}"
        dense = i % 2
        feats[b] = {"connections": 100 + i, "density": float(dense)}
        for c in m.COSTS:
            # dense boards do best at cost 12, sparse at default
            opens = 20 - (8 if (dense and c == "12") else 0) + (5 if (not dense and c == "12") else 0) + (3 if c == "100" else 0)
            rows.append({"board": b, "cost": c, "opens": opens, "connections": 100 + i,
                         "partial": {"score": 1 - opens / 100}})
    return rows, feats


def test_model_beats_defaults_on_fake_rows():
    rows, feats = fake()
    res = m.evaluate(rows, feats)
    assert res["boards"] == 12
    assert res["model"]["opens"] < res["always_default"]["opens"]
    assert res["model"]["opens"] < res["always_" + res["best_global"]]["opens"]
    assert res["beats_default_and_global"]


def test_incomplete_boards_dropped():
    rows, feats = fake()
    rows = [r for r in rows if not (r["board"] == "b0" and r["cost"] == "25")]
    assert m.evaluate(rows, feats)["boards"] == 11


def test_out_of_range_flags_big_board():
    feats = {"a": {"connections": 100}, "b": {"connections": 400}, "big": {"connections": 1600}, "mid": {"connections": 200}}
    r = m.out_of_range(feats, ["a", "b"], ["big", "mid"])
    assert "connections" in r["big"] and r["mid"] == {}
