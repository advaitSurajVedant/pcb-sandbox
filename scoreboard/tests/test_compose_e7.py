"""scoreboard/tools/compose_e7.py: the witness of a row scored again under e7 and the composed runs (pcb-cead)."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scoreboard/tools"))
import compose_e7  # noqa: E402

TIERS = {"evaluator": "e7", "T0_integrity_ok": True, "T1_shorts": 0, "T2_legal_completion": 0.9, "T3_drc_errors": 1,
         "T4_constraint_violations": 0, "T5_wl_ratio": 1.2, "T5_vias": 3, "T5_runtime_s": 9.0, "clean_pass": False,
         "flags": []}
MAP = [{"run": "runX", "suite": "dev-v2", "out": "out/lab", "plan_label": "lab"},
       {"run": "runX", "suite": "dev-v2", "out": "out/extra", "plan_label": "extra", "extra": "rr"}]


def tree(tmp_path, monkeypatch, row=None, child=None, full=None):
    monkeypatch.setattr(compose_e7, "ROOT", tmp_path)
    d = tmp_path / "out/lab"
    (d / "p0").mkdir(parents=True)
    t = {"name": "p0", "board": "b1", "run": "runX", "exit": 0, "evaluator": "e7", "cap": 200,
         "sha_ok": {"input_is_row": True, "routed_is_row": True, "stored_unchanged_after": True}} | (row or {})
    (d / "table.json").write_text(json.dumps({"head": {"evaluator": "e7", "cap": 200, "head": compose_e7.RELEASE_COMMIT,
                                                       "eval_status": ""}, "rows": [t]}))
    c = {"name": "p0", "evaluator": "e7", "input_sha256": "i", "routed_sha256": "r", "tiers": dict(TIERS)} | (child or {})
    (d / "p0/child.log").write_text("noise\n" + json.dumps({"not": "the row"}) + "\n" + json.dumps(c) + "\n")
    (d / "p0/tiers-full.json").write_text(json.dumps(dict(TIERS) | (full or {})))
    return compose_e7.rescored("runX", "dev-v2", MAP, [])


def test_a_witnessed_row_is_taken_with_the_hashes_that_were_scored(tmp_path, monkeypatch):
    out = tree(tmp_path, monkeypatch)
    assert list(out) == ["b1"]  # the label marked "extra" is not read
    x = out["b1"]
    assert x["ok"] is True and x["tiers"] == TIERS and (x["input_sha256"], x["routed_sha256"]) == ("i", "r")
    assert x["out"] == "out/lab" and x["label"] == "lab"


@pytest.mark.parametrize("change", [
    {"row": {"exit": 1}}, {"row": {"not_scored": "no routed board"}}, {"row": {"evaluator": "e6"}},
    {"row": {"cap": 30}}, {"row": {"run": "another"}},
    {"row": {"sha_ok": {"input_is_row": True, "routed_is_row": False, "stored_unchanged_after": True}}},
    {"row": {"sha_ok": {"input_is_row": True, "routed_is_row": True}}},
    {"child": {"tiers": dict(TIERS) | {"evaluator": "e6"}}}, {"child": {"tiers": None}},
    {"full": {"T2_legal_completion": 0.8}}, {"full": {"evaluator": "e6"}}, {"full": {"clean_pass": True}},
])
def test_a_row_without_its_witness_is_not_taken(tmp_path, monkeypatch, change):
    assert tree(tmp_path, monkeypatch, **change)["b1"]["ok"] is False


def test_a_board_scored_twice_is_a_problem(tmp_path, monkeypatch):
    tree(tmp_path, monkeypatch)
    problems = []
    compose_e7.rescored("runX", "dev-v2", [MAP[0], MAP[0]], problems)
    assert any("second re-scored row for b1" in p for p in problems)


def test_job_record_must_be_done_by_the_router(tmp_path, monkeypatch):
    monkeypatch.setattr(compose_e7, "ROOT", tmp_path)
    good = {"id": "r", "suite": "s", "status": "done", "rc": 0, "router_commit": compose_e7.ROUTER_COMMIT}
    for rec, bad in ((good, False), (good | {"rc": 1}, True), (good | {"router_commit": "abc"}, True),
                     (good | {"censored": ["b"]}, True), (good | {"id": "other"}, True)):
        (tmp_path / "rec.json").write_text(json.dumps({"runs": [rec]}))
        problems = []
        compose_e7.record_of("rec.json", "r", "s", problems)
        assert bool(problems) is bad


def test_names_and_rule():
    assert compose_e7.composed_id(2) == "fr-keepout@v21-e7-c2" and compose_e7.ALLOWED_EVAL_DIFF == {"eval/RELEASES"}
    assert compose_e7.RELEASE == "e7" and compose_e7.PRUNE_CAP == 200 and compose_e7.SUITES["dev-v1"] == ("dev", 97)


def test_composed_runs_on_disk_are_what_the_tool_writes(monkeypatch, capsys):
    """With runs/ on disk (not in git): --check finds every composed file and link as a fresh compose gives it."""
    if not (ROOT / compose_e7.OUT_RECORD).exists():
        pytest.skip("the composed runs are not on this machine")
    monkeypatch.setattr(sys, "argv", ["compose_e7.py", "--check"])
    rc = compose_e7.main()
    out = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert rc == 0 and out["problems"] == []
    for n in (1, 2, 3):
        m = json.loads((ROOT / "runs/eval" / compose_e7.composed_id(n) / "dev-v2/summary.json").read_text())["meta"]
        assert m["evaluator"] == "e7" and m["composed"]["rows_scored_again"] == 54 and len(m["composed"]["rows_fresh"]) == 2
