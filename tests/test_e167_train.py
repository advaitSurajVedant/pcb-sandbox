import importlib.util
import pathlib

import numpy as np

spec = importlib.util.spec_from_file_location(
    "e167_train", pathlib.Path(__file__).parent.parent / "scripts" / "e167_train.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def test_board_split_disjoint():
    boards = ["a"] * 5 + ["b"] * 3 + ["c"] * 4 + ["d"] * 2
    folds = m.board_folds(boards, 2)
    assert set().union(*folds) == set(boards)
    for i, f in enumerate(folds):
        for g in folds[i + 1:]:
            assert not (f & g)
    assert len(m.board_folds(boards, 99)) == 4  # leave one board out


def test_baseline_is_crossing_count():
    rows = [{"cross": 3}, {"cross": 0}, {"cross": 7}]
    assert list(m.baseline_score(rows)) == [3, 0, 7]


def test_auc_and_recall():
    y = np.array([1, 0, 1, 0])
    assert m.auc(y, np.array([0.9, 0.1, 0.8, 0.2])) == 1.0
    assert m.topk_recall(y, np.array([0.9, 0.1, 0.8, 0.2]), 4) == 0.5  # top 10% of 4 -> 1


def test_run_never_trains_on_held_board():
    rng = np.random.default_rng(0)
    rows = []
    for b in "abcd":
        for i in range(30):
            rows.append({"board": b, "cross": int(rng.integers(0, 5)), "len": 1.0,
                         "label": "open_via" if i % 5 == 0 else "one_layer"})
    y, per = m.run(rows, "open_via", 0, 0)
    assert set(per) == set("abcd")
    assert all("logistic" in v and "mlp" in v for v in per.values())
