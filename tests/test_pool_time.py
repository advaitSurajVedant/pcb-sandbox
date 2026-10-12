import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from pool_time import word  # noqa: E402


def r(closed=False, below=False, loaded=False, routed=True):
    return {"closed": closed, "below_band": below, "loaded": loaded, "routed": routed}


def test_closes():
    assert word([r(True)] * 3 + [r()] * 3) == ("TIME-CLOSES", 6)


def test_partly():
    assert word([r(True, True)] * 2 + [r(below=True)] * 2 + [r()] * 2) == ("TIME-PARTLY", 6)


def test_no():
    assert word([r(True)] + [r(below=True)] * 2 + [r()] * 3) == ("TIME-NO", 6)


def test_partly_small_n_needs_all():
    assert word([r(below=True)] * 4)[0] == "TIME-PARTLY"
    assert word([r(below=True)] * 3 + [r()])[0] == "TIME-NO"


def test_cut_and_loaded():
    assert word([r(True)] * 3 + [r(routed=False)] * 3)[0] == "CUT"
    assert word([r(True, loaded=True)] * 3 + [r()] * 3)[0] == "CUT"
