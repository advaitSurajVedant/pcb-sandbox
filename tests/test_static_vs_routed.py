import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from static_vs_routed import auc, sign_count, spearman  # noqa: E402


def test_auc():
    assert auc([3, 4, 1, 2], [True, True, False, False]) == 1.0
    assert auc([1, 2, 3, 4], [True, True, False, False]) == 0.0
    assert auc([1, 1], [True, False]) == 0.5


def test_sign_count():
    # higher static loses more in 3 of 4 counted pairs; the equal-loss pair is dropped
    k, n, p = sign_count([(2, 1, 1, 0), (3, 2, 1, 0), (5, 1, 1, 0), (2, 0, 1, 1), (1, 1, 2, 1)])
    assert (k, n) == (3, 4) and abs(p - 0.625) < 1e-9
    assert sign_count([]) == (0, 0, None)


def test_spearman():
    assert abs(spearman([1, 2, 3, 4], [10, 20, 30, 40]) - 1) < 1e-9
    assert spearman([1, 2], [1, 2]) is None
