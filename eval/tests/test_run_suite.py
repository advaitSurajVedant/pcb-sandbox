"""eval/run_suite.py: the harness runs a candidate under the budget and fails closed on every way it can go wrong."""
import json
import sys

import pytest

from eval import compare, run_suite
from eval.baselines import publish
from eval.tests.test_suites import mini_manifest

PY = sys.executable


@pytest.fixture(scope="module")
def mini(tmp_path_factory):
    d = tmp_path_factory.mktemp("mini")
    return mini_manifest(d), mini_manifest(d / "fast", budget=2, suite="mini-fast"), d


def run(mini, command, fast=False):
    p, pf, d = mini
    spec = {"id": "t", "command": command, "seeds": [0]}
    return run_suite.run(spec, str(pf if fast else p), skip_gate=True, out_root=d / "eval", suite_root=d / "suites")


def tiers(summary):
    return summary["rows"][0]["tiers"]


def test_null_candidate_scores_unrouted(mini):
    s = run(mini, [PY, "-m", "eval.baselines.null", "{input}", "{output}"])
    r, t = s["rows"][0], tiers(s)
    assert r["status"] == "ok" and r["routed_sha256"] == r["input_sha256"]
    assert t["T0_integrity_ok"] and t["T1_shorts"] == 0 and t["T2_legal_completion"] == 0.0 and not t["clean_pass"]
    assert s["meta"]["canary_gate"].startswith("skipped") and s["aggregate"]["n"] == 1
    # rows keep the raw KiCad short count next to the T1 detail (PROTOCOL §8)
    assert t["detail"]["shorts"]["kicad_short_violations"] == 0


def test_timeout_is_error_and_killed(mini):
    s = run(mini, [PY, "-c", "import time; time.sleep(60)"], fast=True)
    r, t = s["rows"][0], tiers(s)
    assert r["status"] == "timeout" and r["runtime_s"] < 10
    assert t["flags"] == ["error"] and t["T0_integrity_ok"] is False and t["T2_legal_completion"] is None


def test_crash_is_error_even_with_output(mini):
    s = run(mini, [PY, "-c", "import shutil,sys; shutil.copy(sys.argv[1], sys.argv[2]); sys.exit(3)",
                   "{input}", "{output}"])
    assert s["rows"][0]["status"] == "exit 3" and tiers(s)["flags"] == ["error"]


def test_missing_output_is_error(mini):
    s = run(mini, [PY, "-c", "pass"])
    assert tiers(s)["flags"] == ["error"] and "no output" in tiers(s)["detail"]["error"]


def test_candidate_cannot_edit_rules_next_to_output(mini):
    code = ("import json,shutil,sys; i,o=sys.argv[1:3]; shutil.copy(i,o); p=json.load(open(i[:-4]+'_pro'));"
            "p['board']['design_settings']['rules']['min_clearance']=0.3; json.dump(p,open(o[:-4]+'_pro','w'))")
    s = run(mini, [PY, "-c", code, "{input}", "{output}"])
    assert tiers(s)["T0_integrity_ok"] is False


def test_copying_the_reference_counts_as_integrity_failure(mini):
    d = mini[2]
    ref = d / "suites" / "ecc83-pp" / "reference.kicad_pcb"
    s = run(mini, [PY, "-c", f"import shutil,sys; shutil.copy({str(ref)!r}, sys.argv[1])", "{output}"])
    t = tiers(s)
    assert t["T0_integrity_ok"] and t["clean_pass"] and "copy" in t["flags"]  # metrics flags it ...
    assert compare.board_value([t])["T0"] is False                            # ... and compare fails it
    assert compare.aggregate(s["rows"])["clean_pass_rate"] == 0.0


def test_publish_labels_ungated_runs_informational(mini, tmp_path):
    run(mini, [PY, "-m", "eval.baselines.null", "{input}", "{output}"])
    summary = mini[2] / "eval" / "t" / "mini" / "summary.json"
    rep = json.loads(publish.publish(summary, tmp_path).read_text())
    assert rep["id"] == "t-mini-v0" and rep["status"].startswith("informational")
    assert rep["boards"][0]["tiers"]["T2_legal_completion"] == 0.0 and rep["aggregate"]["n"] == 1
