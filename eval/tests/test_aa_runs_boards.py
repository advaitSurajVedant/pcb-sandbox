"""eval/jobs/aa_runs.py: a run that names boards (the one re-run of changed boards) is checked before launch."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "eval" / "jobs"))

import aa_runs  # noqa: E402

REL = aa_runs.git("rev-parse", "--short=7", "HEAD")
SUITE = "smoke"


def some_boards(n=2):
    ids = sorted(aa_runs.suite_boards(REL, SUITE))
    assert len(ids) >= n
    return ids[:n]


def test_boards_problem():
    a, b = some_boards()
    assert aa_runs.boards_problem(REL, SUITE, [a, b]) is None
    assert "non-empty list" in aa_runs.boards_problem(REL, SUITE, [])
    assert "non-empty list" in aa_runs.boards_problem(REL, SUITE, [a, a])
    assert "non-empty list" in aa_runs.boards_problem(REL, SUITE, f"{a},{b}")
    assert "not in the suite" in aa_runs.boards_problem(REL, SUITE, [a, "no-such-board"])
    assert "not in the suite" in aa_runs.boards_problem(REL, SUITE, [f"{a},{b}"])
    assert aa_runs.suite_boards(REL, "no-such-suite") == set()


def plan_for(tmp_path, boards):
    spec = tmp_path / "a.json"
    spec.write_text(json.dumps({"id": "aa-test-boards-id", "command": ["true"], "seeds": [0]}))
    return {"name": "t", "release_commit": REL, "worktree": "runs/wt/aa-test-nonexistent", "record": "x.json",
            "runs": [{"spec": str(spec), "suite": SUITE, "router_commit": REL, "boards": boards}]}


def test_preflight_checks_boards(tmp_path):
    good = some_boards()
    problems, runs = aa_runs.preflight(plan_for(tmp_path, good))
    assert problems == [] and runs[0]["boards"] == good
    problems, _ = aa_runs.preflight(plan_for(tmp_path, good + ["no-such-board"]))
    assert len(problems) == 1 and "aa-test-boards-id" in problems[0] and "not in the suite" in problems[0]


def test_dry_run_shows_the_board_count(tmp_path, capsys):
    p = tmp_path / "plan.json"
    p.write_text(json.dumps(plan_for(tmp_path, some_boards())))
    assert aa_runs.main([str(p), "--dry-run"]) == 0
    out = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert out["problems"] == [] and out["runs"][0].endswith("[2 boards]")
