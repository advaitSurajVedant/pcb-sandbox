"""scoreboard/tools/set_champion.py (pcb-j7g). Every test works in a temp tree: the live champions.json is
never opened for writing. The replay test repeats the pcb-eci hand edit: champions.json before it (0df05d8) plus
the pcb-eci arguments must give the smoke-v1 champion fields of the commit that made the edit (1a5b7ac; equal to
HEAD's smoke-v1 entry on 2026-10-10), decided_by and since aside."""
import datetime
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scoreboard/tools"))
import report_candidate as rc  # noqa: E402
import set_champion as sc  # noqa: E402

BEFORE, AFTER = "0df05d8", "1a5b7ac"
RESULTS = "scoreboard/baselines/fr-keepout-v16-e3-smoke-v1.json"
RUN = "runs/eval/fr-keepout@v16-e3/smoke/summary.json"
ECI = ["--suite-key", "smoke-v1", "--candidate", "fr-keepout@v16", "--router-commit", "20c48ec",
       "--evaluator", "e3", "--run", RUN, "--results", RESULTS, "--decided-by", "replay of pcb-eci"]
FIELDS = ("champion", "champion_spec", "champion_router_commit", "champion_results", "champion_run",
          "champion_evaluator", "previous_champion")


def git_show(ref):
    r = subprocess.run(["git", "-C", str(ROOT), "show", ref], capture_output=True, text=True)
    if r.returncode != 0:
        pytest.skip(f"git show {ref} failed (shallow clone?)")
    return r.stdout


def no_decided_by(x):
    return {k: no_decided_by(v) for k, v in x.items() if k != "decided_by"} if isinstance(x, dict) else x


def live_sha():
    return hashlib.sha256((ROOT / "scoreboard/champions.json").read_bytes()).hexdigest()


@pytest.fixture
def tree(tmp_path, monkeypatch):
    """A temp main tree: champions.json as before pcb-eci, the published v16 e3 smoke rows and their run."""
    monkeypatch.setattr(rc, "MAIN", tmp_path)
    live = live_sha()
    pub_text = (ROOT / RESULTS).read_text()
    for p, text in ((RESULTS, pub_text), (RUN, rc.rebuild_summary_text(json.loads(pub_text))),
                    ("scoreboard/champions.json", git_show(f"{BEFORE}:scoreboard/champions.json"))):
        (tmp_path / p).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / p).write_text(text)
    f = tmp_path / "scoreboard/champions.json"
    yield tmp_path, f, ["--file", str(f)] + ECI
    assert live_sha() == live, "the live scoreboard/champions.json changed during a test"


def test_replay_of_pcb_eci(tree, capsys):
    root, f, args = tree
    before = json.loads(f.read_text())
    sc.main(args)
    out = json.loads(capsys.readouterr().out)
    got = json.loads(f.read_text())
    want = json.loads(git_show(f"{AFTER}:scoreboard/champions.json"))["suites"]["smoke-v1"]
    new = got["suites"]["smoke-v1"]
    assert {k: no_decided_by(new[k]) for k in FIELDS} == {k: no_decided_by(want[k]) for k in FIELDS}
    assert new["previous_champion"]["decided_by"] == before["suites"]["smoke-v1"]["decided_by"]
    assert new["since"] == datetime.date.today().isoformat() and new["decided_by"] == "replay of pcb-eci"
    assert list(new) == list(want)  # same key order as the hand edit
    kept = [k for k in new if not sc.champion_key(k)]
    assert {k: new[k] for k in kept} == {k: before["suites"]["smoke-v1"][k] for k in kept}
    assert {k: v for k, v in got.items() if k != "suites"} == {k: v for k, v in before.items() if k != "suites"}
    assert {k: v for k, v in got["suites"].items() if k != "smoke-v1"} == \
           {k: v for k, v in before["suites"].items() if k != "smoke-v1"}
    assert out["rows_equal"] is True and out["written"] is True and out["review"] == []
    assert out["old"]["champion"] == "fr-keepout@v13" and out["new"]["champion"] == "fr-keepout@v16"
    assert f.read_text() == json.dumps(got, indent=1) + "\n" and not list(f.parent.glob("*.tmp-*"))


def test_dry_run_writes_nothing(tree, capsys):
    _, f, args = tree
    text = f.read_text()
    sc.main(args + ["--dry-run"])
    out = json.loads(capsys.readouterr().out)
    assert f.read_text() == text and out["written"] is False and out["rows_equal"] is True


def test_second_call_is_refused(tree):
    _, f, args = tree
    sc.main(args)
    text = f.read_text()
    with pytest.raises(SystemExit, match="already names"):
        sc.main(args)
    assert f.read_text() == text


def test_rows_that_differ_are_refused(tree):
    root, f, args = tree
    text = f.read_text()
    run = root / RUN
    run.write_text(run.read_text().replace('"runtime_s": ', '"runtime_s": 1', 1))
    with pytest.raises(SystemExit, match="rows differ"):
        sc.main(args)
    assert f.read_text() == text


def test_missing_run_is_refused_and_not_rebuilt(tree):
    root, f, args = tree
    text = f.read_text()
    (root / RUN).unlink()
    with pytest.raises(SystemExit, match="missing"):
        sc.main(args)
    assert not (root / RUN).exists() and f.read_text() == text


@pytest.mark.parametrize("flag, value, match", [
    ("--evaluator", "e5", "results status"),
    ("--candidate", "fr-keepout@v15", "version"),
    ("--candidate", "other@v16", "results candidate"),
    ("--router-commit", "0000000", "has version None"),
    ("--suite-key", "dev-v1", "suite_version"),
    ("--suite-key", "nope-v9", "no suite"),
    ("--candidate", "fr-keepout", "not <id>@v<N>"),
])
def test_wrong_argument_is_refused(tree, flag, value, match):
    _, f, args = tree
    text = f.read_text()
    args = list(args)
    args[args.index(flag) + 1] = value
    with pytest.raises(SystemExit, match=match):
        sc.main(args)
    assert f.read_text() == text


def test_bar_entry_nests_every_champion_key_and_lists_review(tree, capsys):
    """An entry in the 3-run bar shape: nothing of the old champion stays at the top of the entry."""
    _, f, args = tree
    d = json.loads(f.read_text())
    e = d["suites"]["smoke-v1"]
    e.pop("champion_run")
    e |= {"champion_runs": ["a", "b", "c"], "champion_bar": "mean of 3", "champion_mean_T2": {"real": 0.9},
          "noise": "scoreboard/noise/x.json", "note": "bar of fr-keepout@v13"}
    f.write_text(json.dumps(d, indent=1) + "\n")
    sc.main(args)
    out = json.loads(capsys.readouterr().out)
    new = json.loads(f.read_text())["suites"]["smoke-v1"]
    assert not {"champion_runs", "champion_bar", "champion_mean_T2"} & set(new)
    assert new["previous_champion"]["champion_runs"] == ["a", "b", "c"]
    assert new["previous_champion"]["champion_bar"] == "mean of 3"
    assert new["champion_run"] == RUN and out["review"] == ["note", "noise"]


def test_spec_version_at_reads_the_repo():
    if rc.git(ROOT, "rev-parse", "--verify", "20c48ec^{commit}") is None:
        pytest.skip("commit 20c48ec not in this clone")
    assert sc.spec_version_at("20c48ec", "router/candidates/fr-keepout.json") == 16
    assert sc.spec_version_at("20c48ec", "router/candidates/none.json") is None
