"""Script entry points that tools/gpu-run can start (it runs `uv run python <script>`, never -m) behave like -m."""
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


def run(*argv):
    return subprocess.run([sys.executable, *argv], cwd=ROOT, capture_output=True, text=True, timeout=120)


@pytest.mark.parametrize("script", ["eval/run_suite.py", "eval/jobs/score_release.py"])
def test_script_help_from_repo_root(script):
    r = run(script, "--help")
    assert r.returncode == 0, r.stderr[-2000:]
    assert r.stdout.startswith("usage:")


def test_run_suite_script_matches_module():
    as_script, as_module = run("eval/run_suite.py", "--help"), run("-m", "eval.run_suite", "--help")
    assert as_script.returncode == as_module.returncode == 0
    assert as_script.stdout == as_module.stdout


def test_score_release_entry_passes_argv_through():
    direct, entry = run("scoreboard/tools/score_release.py", "--help"), run("eval/jobs/score_release.py", "--help")
    assert direct.returncode == entry.returncode == 0
    assert direct.stdout == entry.stdout
