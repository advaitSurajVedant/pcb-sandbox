import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import ss_run as S  # noqa: E402


def test_early_class():
    iv = [10, 11, 12, 13]
    assert S.early_class([5, 9], iv) == "X-EARLY-HOLDS"
    assert S.early_class([14, 20], iv) == "X-EARLY-REVERSED"
    assert S.early_class([9, 11], iv) == "OVERLAP"
    assert S.early_class([5, None], iv) == "OUT"
    assert S.early_class([5], iv) == "OUT"
    assert S.early_class([5, 9], [10, 11, 12]) == "OUT"
    assert S.early_class([10, 9], iv) == "OVERLAP"  # equal to min(I) is not below


def test_dirs():
    r = {"board": "b", "side": "X0", "rep": 2}
    assert S.early_dir(r).name == "X0-e2"
    assert S.conf_dir(r).name == "X0-r2"
