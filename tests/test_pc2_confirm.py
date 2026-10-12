import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from pc2_confirm import cls, word  # noqa: E402


def test_classes():
    assert cls([5, 6], [7, 9]) == "HOLDS"
    assert cls([8, 9], [5, 7]) == "REVERSED"
    assert cls([5, 8], [7, 9]) == "OVERLAP"
    assert cls([7, 7], [7, 9]) == "OVERLAP"  # tie
    assert cls([5], [7, 9]) == "OUT"


def test_words():
    assert word(["HOLDS"] * 4 + ["OVERLAP"] * 3) == ("PLACEMENT-EFFECT", 7)
    assert word(["HOLDS"] * 3 + ["OVERLAP"] * 4) == ("LEAN", 7)
    assert word(["HOLDS"] * 2 + ["REVERSED"] * 5) == ("RESAMPLING", 7)
    assert word(["HOLDS"] * 5 + ["OUT"] * 2) == ("NOT MEASURED", 5)
