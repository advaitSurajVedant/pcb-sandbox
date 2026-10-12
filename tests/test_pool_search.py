import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import pool_search as ps


def rec(s0, trials, ret):
    t = [{"setting": ps.STATE0, "value": s0}] + [{"setting": n, "value": v} for n, v in trials]
    return {"trials": t, "returned": ret}


def test_classes():
    assert ps.classify(rec([0, 0, 0], [("icm4", [0, 0, 0])], ps.STATE0), 3, 3) == "S0-CLOSED"
    assert ps.classify(rec([0, 3, 0], [("icm4", [0, 0, 0])], "icm4"), 3, 3) == "CLOSED"
    assert ps.classify(rec([0, 9, 0], [("icm4", [0, 5, 0])], "icm4"), 9, 9) == "BETTER"
    assert ps.classify(rec([0, 9, 0], [("icm4", [0, 8, 0])], "icm4"), 9, 9) == "SAME"  # gain 1 < 2
    assert ps.classify(rec([0, 9, 0], [("icm4", [0, 6, 0])], "icm4"), 9, 15) == "SAME"  # gain 3 <= |a-b| 6
    assert ps.classify(rec([0, 9, 0], [("icm4", None)], ps.STATE0), 9, 9) == "CUT"
    assert ps.classify(rec(None, [("icm4", [0, 1, 0])], "icm4"), 9, 9) == "CUT"
    assert ps.classify(None, 9, 9) == "CUT"


def rows(**k):
    out = []
    for c, n in k.items():
        out += [{"cls": c.replace("_", "-"), "loaded": False, "confirmed": False} for _ in range(n)]
    return out


def test_words():
    r = rows(SAME=12, CLOSED=3)
    for x in r[-3:]:
        x["confirmed"] = True
    assert ps.word(r) == ("SEARCH-CLOSES", 15)
    assert ps.word(rows(SAME=10, BETTER=5)) == ("SEARCH-PARTLY", 15)
    assert ps.word(rows(SAME=15)) == ("SEARCH-NO", 15)
    assert ps.word(rows(SAME=13, CUT=3)) == ("NOT MEASURED", 13)
    r = rows(SAME=14, CLOSED=1)
    r[0]["loaded"] = True
    assert ps.word(r) == ("SEARCH-NO", 14)
    r[1]["loaded"] = True
    assert ps.word(r)[0] == "NOT MEASURED"
