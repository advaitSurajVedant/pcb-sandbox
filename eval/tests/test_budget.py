"""e13 time budget (eval/budget.py): the rule, the frozen records, the gate on the release name."""
import json

import pytest

from eval import budget, metrics


@pytest.fixture(autouse=True)
def _e13_unless_set(monkeypatch):
    """The e13 tests below describe the e13 rule; tests that need another release set it themselves."""
    monkeypatch.setattr(metrics, "EVALUATOR", "e13")


def test_rule_values():
    assert budget.route_s(14) == 600.0
    assert budget.route_s(200) == 600.0
    assert budget.route_s(619) == 1857.0
    assert budget.route_s(1652) == 4956.0
    assert budget.route_s(5000) == 7200.0
    assert budget.place_route_s(1652) == 9912.0


@pytest.mark.parametrize("suite", sorted(budget.SUITE_FILES))
def test_records_match_the_manifest(suite):
    rec = budget.load(suite)  # raises when the record is not the rule applied to the manifest
    man = json.loads(budget.SUITE_FILES[suite].read_text())
    assert sorted(rec["boards"]) == sorted(b["id"] for b in man["boards"])
    assert all(600.0 <= b["route_s"] <= 7200.0 for b in rec["boards"].values())


def test_dev_v2_large_boards():
    b = budget.load("dev-v2-rs2")["boards"]
    aleste = [v for k, v in b.items() if "Aleste" in k][0]
    assert aleste["route_s"] == 4956.0 and aleste["required"] == 1652


def test_gate_on_release_name(monkeypatch):
    monkeypatch.setattr(metrics, "EVALUATOR", "e12")
    assert budget.live() is False
    assert budget.for_board("dev-v2-rs2", next(iter(budget.load("dev-v2-rs2")["boards"]))) is None
    monkeypatch.setattr(metrics, "EVALUATOR", "e13")
    assert budget.live() is True
    bid = next(iter(budget.load("dev-v2-rs2")["boards"]))
    assert budget.for_board("dev-v2-rs2", bid)["route_s"] >= 600.0
    assert budget.for_board("dev-v2", "x") is None  # a suite without a record keeps its manifest budget
    monkeypatch.setattr(metrics, "EVALUATOR", "e14")
    assert budget.live() is True


def test_record_tamper_is_refused(tmp_path, monkeypatch):
    rec = json.loads((budget.REC_DIR / "dev-v2-rs2.json").read_text())
    first = next(iter(rec["boards"]))
    rec["boards"][first]["route_s"] = 1.0
    (tmp_path / "dev-v2-rs2.json").write_text(json.dumps(rec))
    monkeypatch.setattr(budget, "REC_DIR", tmp_path)
    with pytest.raises(RuntimeError):
        budget.load("dev-v2-rs2")


def test_e14_rule_and_records(monkeypatch):
    monkeypatch.setattr(metrics, "EVALUATOR", "e14")
    assert budget.route_s(14) == 600.0
    assert budget.route_s(200) == 1200.0
    assert budget.route_s(1652) == 9912.0
    assert budget.route_s(5000) == 14400.0
    assert budget.place_route_s(1652) == 19824.0
    for suite in sorted(budget.SUITE_FILES):
        rec = budget.load(suite)  # the e14 record file, recomputed from the manifest
        assert budget.rec_path(suite).name == f"{suite}-e14.json"
        assert all(600.0 <= b["route_s"] <= 14400.0 for b in rec["boards"].values())
    monkeypatch.setattr(metrics, "EVALUATOR", "e13")
    assert budget.route_s(1652) == 4956.0 and budget.rec_path("dev-v2-rs2").name == "dev-v2-rs2.json"
