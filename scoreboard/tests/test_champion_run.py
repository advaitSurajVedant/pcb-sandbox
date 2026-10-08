"""scoreboard/tools/report_candidate.py: champion rows come from the pinned champion_run (pcb-urr)."""
import hashlib
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scoreboard/tools"))
import report_candidate as rc  # noqa: E402

SPEC = {"id": "fr-keepout", "command": ["true"], "seeds": [0]}
META = {"candidate": "fr-keepout", "evaluator": "e2", "suite": "smoke", "suite_version": "smoke-v1",
        "suite_sha256": "x", "spec": SPEC}


def summary_text(meta, n=2, t2=1.0):
    """A summary.json text in eval/run_suite.py's row layout (candidate_info before tiers, detail last)."""
    rows = [{"board": f"b{i}", "seed": 0, "status": "ok", "runtime_s": 1.5, "input_sha256": "i", "routed_sha256": "r",
             "candidate_info": {"keepouts": i} if i else None,
             "tiers": {"T0_integrity_ok": True, "T1_shorts": 0, "T2_legal_completion": t2, "T3_drc_errors": 0,
                       "clean_pass": True, "flags": [], "detail": {"required": 3}}} for i in range(n)]
    return json.dumps({"meta": meta, "rows": rows, "aggregate": {"n": n}}, indent=1)


def publish(text):
    """Same layout as eval/baselines/publish.publish (status fixed to e2)."""
    s = json.loads(text)
    boards = [{k: r[k] for k in ("board", "seed", "status", "runtime_s", "input_sha256", "routed_sha256")}
              | {"tiers": {k: v for k, v in r["tiers"].items() if k != "detail"},
                 "detail": r["tiers"].get("detail", {}), "candidate_info": r.get("candidate_info")}
              for r in s["rows"]]
    return {"id": "x", "status": "e2", "summary_sha256": hashlib.sha256(text.encode()).hexdigest(),
            "meta": s["meta"], "aggregate": s["aggregate"], "boards": boards}


@pytest.fixture
def tree(tmp_path, monkeypatch):
    """A main tree with a published champion fr-keepout@v13 on smoke-v1 and its pinned champion_run path."""
    monkeypatch.setattr(rc, "MAIN", tmp_path)
    text = summary_text(dict(META))
    pub = tmp_path / "scoreboard/baselines/fr-keepout-v13-smoke-v1.json"
    pub.parent.mkdir(parents=True)
    pub.write_text(json.dumps(publish(text), indent=1) + "\n")
    cs = {"champion": "fr-keepout@v13", "champion_results": "scoreboard/baselines/fr-keepout-v13-smoke-v1.json",
          "champion_run": "runs/eval/fr-keepout@v13/smoke/summary.json"}
    return tmp_path, cs, text


def test_rebuild_inverts_publish():
    text = summary_text(dict(META), n=3)
    assert rc.rebuild_summary_text(publish(text)) == text


def test_missing_champion_run_is_rebuilt(tree):
    root, cs, text = tree
    rows, check = rc.baseline_rows("fr-keepout@v13", "champion", cs, "smoke-v1", "smoke")
    run = root / cs["champion_run"]
    assert run.read_text() == text
    assert check["rows_equal"] and check["rebuilt_from_published"] and check["run"] == cs["champion_run"]
    assert len(rows["rows"]) == 2


def test_equal_champion_run_is_read(tree):
    root, cs, text = tree
    run = root / cs["champion_run"]
    run.parent.mkdir(parents=True)
    run.write_text(text)
    _, check = rc.baseline_rows("fr-keepout@v13", "champion", cs, "smoke-v1", "smoke")
    assert check["rows_equal"] and "rebuilt_from_published" not in check


def test_overwritten_champion_run_stops(tree):
    root, cs, _ = tree
    run = root / cs["champion_run"]
    run.parent.mkdir(parents=True)
    run.write_text(summary_text(dict(META), n=1))  # e.g. a 1-board subset run wrote over it
    with pytest.raises(SystemExit, match="overwritten"):
        rc.baseline_rows("fr-keepout@v13", "champion", cs, "smoke-v1", "smoke")


def test_unrebuildable_published_stops(tree):
    root, cs, _ = tree
    pub = root / cs["champion_results"]
    p = json.loads(pub.read_text())
    p["summary_sha256"] = "0" * 64
    pub.write_text(json.dumps(p))
    with pytest.raises(SystemExit, match="does not reproduce"):
        rc.baseline_rows("fr-keepout@v13", "champion", cs, "smoke-v1", "smoke")
    assert not (root / cs["champion_run"]).exists()


def test_unpinned_id_reads_runs_eval_and_flags(tree):
    root, cs, _ = tree
    sp = root / "runs/eval/other/smoke/summary.json"
    sp.parent.mkdir(parents=True)
    sp.write_text(summary_text(dict(META), n=1))
    _, check = rc.baseline_rows("other", "champion", cs, "smoke-v1", "smoke")
    assert check["run"] == "runs/eval/other/smoke/summary.json" and check["rows_equal"] is False


def write_main_inputs(root, cs):
    spec = root / "router/candidates/fr-keepout.json"
    spec.parent.mkdir(parents=True)
    spec.write_text(json.dumps(SPEC))
    run = root / "runs/eval/fr-keepout/smoke/summary.json"
    run.parent.mkdir(parents=True)
    run.write_text(summary_text(dict(META), t2=0.9))
    ref = root / "runs/eval/fr/smoke/summary.json"
    ref.parent.mkdir(parents=True)
    ref.write_text(summary_text(dict(META, candidate="fr")))
    (root / "scoreboard/champions.json").write_text(json.dumps(
        {"default": {"champion": "null-router", "reference_baseline": "fr"}, "suites": {"smoke-v1": cs}}))
    return ["--spec", "router/candidates/fr-keepout.json", "--suite", "smoke", "--eval-root", str(ROOT),
            "--out-dir", str(root / "out")]


def test_main_refuses_champion_equal_to_candidate(tree):
    root, cs, _ = tree
    args = write_main_inputs(root, cs)
    with pytest.raises(SystemExit, match="compare the run with itself"):
        rc.main(args + ["--champion", "fr-keepout"])


def test_main_refuses_candidate_run_that_is_the_champion_run(tree):
    root, cs, _ = tree
    args = write_main_inputs(root, cs | {"champion_run": "runs/eval/fr-keepout/smoke/summary.json"})
    pub = root / cs["champion_results"]
    pub.write_text(json.dumps(publish((root / "runs/eval/fr-keepout/smoke/summary.json").read_text())))
    with pytest.raises(SystemExit, match="is the champion run"):
        rc.main(args)


@pytest.mark.parametrize("sv", ["smoke-v1", "dev-v1"])
def test_live_champion_results_rebuild(sv):
    """Every pinned champion in scoreboard/champions.json can rebuild its run byte-identically."""
    cs = json.loads((ROOT / "scoreboard/champions.json").read_text())["suites"][sv]
    if not cs.get("champion_run"):
        pytest.skip(f"{sv} has no champion_run")
    pub = json.loads((ROOT / cs["champion_results"]).read_text())
    text = rc.rebuild_summary_text(pub)
    assert hashlib.sha256(text.encode()).hexdigest() == pub["summary_sha256"]
