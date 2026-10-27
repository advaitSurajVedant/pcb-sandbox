import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from router.fr_keepout import legalize  # noqa: E402

REP = {"violations": [{"type": "clearance", "items": [{"uuid": "a"}, {"uuid": "b"}, {"uuid": "in"}]},
                      {"type": "shorting_items", "items": [{"uuid": "c"}, {"uuid": "d"}]}]}
ORDER = {"a": 1, "b": 5, "c": 2, "d": 3, "in": 0}


def test_default_deletes_all_named(monkeypatch):
    monkeypatch.delenv("PCB_LEGALIZE_SEGMENTS", raising=False)
    assert legalize.offenders(REP, {"a", "b", "c", "d"}, ORDER) == {"a", "b", "c", "d"}


def test_switch_clearance_later_only(monkeypatch):
    monkeypatch.setenv("PCB_LEGALIZE_SEGMENTS", "1")
    assert legalize.offenders(REP, {"a", "b", "c", "d"}, ORDER) == {"b", "c", "d"}
