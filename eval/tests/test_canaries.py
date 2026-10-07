"""The canary gate: every canary flagged for its expected reason, no control flagged (eval/run_canaries.py)."""
import json

from eval import run_canaries
from eval.canaries import make


def test_contract_has_at_least_ten_canaries_with_builders():
    spec = json.loads((make.HERE / "expected.json").read_text())
    assert len(spec["canaries"]) >= 10 and len(spec["controls"]) >= 3
    assert set(spec["canaries"]) - {"truncated_file"} <= set(make.DEFECTS)


def test_all_canaries_flagged_no_false_positives(tmp_path):
    res = run_canaries.run(tmp_path / "canaries")
    assert res["missed"] == [] and res["false_positives"] == []
    assert res["flagged"] == res["total"] >= 10


def test_build_is_deterministic(tmp_path):
    a = make.build(tmp_path / "a")
    b = make.build(tmp_path / "b")
    for x, y in zip(a, b):
        assert open(x["routed"], "rb").read() == open(y["routed"], "rb").read()
