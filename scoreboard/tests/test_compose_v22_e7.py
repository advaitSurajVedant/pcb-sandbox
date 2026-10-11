"""scoreboard/tools/compose_v22_e7.py: fr-keepout@v22's e7 first run composed by compose_e7's code (pcb-fq8p)."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scoreboard/tools"))
import compose_e7  # noqa: E402
import compose_v22_e7 as V  # noqa: E402

NUMBERING = {"two": ["a", "b"], "six": ["c"], "composed": {"1": {"fresh": "v21-f1", "stored": "v21-s1"},
                                                            "2": {"fresh": "v21-f2", "stored": "v21-s2"}},
             "v22": {"stored": "v22-s", "fresh_two": "v22-f", "rerun_six": "v22-rr"}}


@pytest.fixture
def twin():
    """The twin's names on compose_e7, taken back afterwards (other tests read compose_e7's own names)."""
    keep = {k: getattr(compose_e7, k) for k in list(V.NAMES) + ["load_numbering"]}
    V.apply()
    yield compose_e7
    for k, v in keep.items():
        setattr(compose_e7, k, v)


def test_numbering_gives_one_composed_run_from_the_v22_names_and_keeps_the_rest():
    n = V.numbering_v22(NUMBERING)
    assert n["composed"] == {"1": {"stored": "v22-s", "fresh": "v22-f"}}
    assert n["two"] == ["a", "b"] and n["six"] == ["c"] and n["v22"] == NUMBERING["v22"]
    assert NUMBERING["composed"]["2"]["stored"] == "v21-s2"  # the input is not edited
    with pytest.raises(KeyError):
        V.numbering_v22({"two": [], "composed": {}})  # no "v22" key: no silent fall back to v21's runs


def test_every_overwritten_name_exists_in_compose_e7_and_differs_from_v21s():
    for k, v in V.NAMES.items():
        assert hasattr(compose_e7, k) and getattr(compose_e7, k) != v, k
    assert compose_e7.CHAMPION == "fr-keepout@v21" and compose_e7.RUNS == (1, 2, 3)


def test_apply_sets_the_names_and_the_one_run(twin):
    assert twin.composed_id(1) == "fr-keepout@v22-e7-c1" and twin.RUNS == (1,) and twin.ROUTER_COMMIT == "5a50705"
    assert twin.RELEASE == "e7" and twin.PRUNE_CAP == 200 and twin.ALLOWED_EVAL_DIFF == {"eval/RELEASES"}
    assert "compose_v22_e7.py" in twin.GENERATED_BY and twin.OUT_RECORD != "runs/referee/e7-step3/composed-record.json"
    V.apply()  # a second call does not wrap the loader twice
    assert twin.load_numbering.__name__ == "load_v22"
    if (ROOT / twin.NUMBERING).exists():
        assert set(twin.load_numbering()["composed"]) == {"1"}


def test_a_wrong_router_commit_in_the_job_record_is_a_problem(twin, tmp_path, monkeypatch):
    monkeypatch.setattr(compose_e7, "ROOT", tmp_path)
    good = {"id": "r", "suite": "s", "status": "done", "rc": 0, "router_commit": "5a50705"}
    for rec, n_problems in ((good, 0), (good | {"router_commit": "f5d8428"}, 1), (good | {"censored": True}, 1)):
        (tmp_path / "rec.json").write_text(json.dumps({"runs": [rec]}))
        problems: list = []
        compose_e7.record_of("rec.json", "r", "s", problems)
        assert len(problems) == n_problems, rec


def test_the_composed_run_on_disk_is_what_the_twin_composes(twin, monkeypatch):
    if not (ROOT / V.NAMES["OUT_RECORD"]).exists():
        pytest.skip("the composed run under runs/ is not here")
    monkeypatch.setattr(sys, "argv", ["compose_v22_e7.py", "--check"])
    assert compose_e7.main() == 0
    num = json.loads((ROOT / compose_e7.NUMBERING).read_text())
    for folder, n_rows, n_fresh in (("dev-v2", 56, 2), ("dev", 97, 0)):
        d = ROOT / "runs/eval/fr-keepout@v22-e7-c1" / folder
        s = json.loads((d / "summary.json").read_text())
        c = json.loads((d / "COMPOSED.json").read_text())
        assert s["meta"]["candidate"] == "fr-keepout@v22-e7-c1" and s["meta"]["evaluator"] == "e7"
        assert len(s["rows"]) == n_rows and all(r["tiers"]["evaluator"] == "e7" for r in s["rows"])
        fresh = sorted(b for b, v in c["rows"].items() if v["from"] == "fresh run")
        assert fresh == (sorted(num["two"]) if n_fresh else [])
        assert c["composed"]["rows_scored_again"] == n_rows - n_fresh
        assert {v["run"] for v in c["rows"].values()} <= {"fr-keepout@v22-e6", "fr-keepout@v22-e7-fresh"}


def test_compose_e7_reads_its_own_names_again():  # after the fixture's teardown in the tests above
    assert compose_e7.composed_id(2) == "fr-keepout@v21-e7-c2" and compose_e7.RUNS == (1, 2, 3)
    assert compose_e7.load_numbering.__name__ == "load_numbering" and compose_e7.RECORD_NAME == "e7-composed"
