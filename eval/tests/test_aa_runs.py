"""Tests for the A/A batch job tooling (eval/jobs/aa_runs.py, eval/jobs/cpu_wrap.py)."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "eval" / "jobs"))

import aa_runs  # noqa: E402
import cpu_wrap  # noqa: E402


def test_cpu_list_ranges():
    assert cpu_wrap.cpu_list({0, 1, 2, 3, 16, 17, 30}) == "0-3,16-17,30"


def test_wrapper_passes_exit_code_and_records_cpu(tmp_path):
    out = tmp_path / "s0" / "routed.kicad_pcb"
    out.parent.mkdir()
    code = "import sys; open(sys.argv[1], 'w').write('x'); print('{\"router\": \"t\"}'); sys.exit(3)"
    r = subprocess.run([sys.executable, str(ROOT / "eval/jobs/cpu_wrap.py"), sys.executable, "-c", code, str(out)],
                       capture_output=True, text=True)
    assert r.returncode == 3
    assert r.stdout.strip().endswith('{"router": "t"}')  # router output passes through unchanged
    info = json.loads((out.parent / "cpu.json").read_text())
    assert info["status"] == "done" and info["rc"] == 3
    assert info["cpu_s"] >= 0 and info["wall_s"] > 0 and info["affinity"]


def test_wrapper_without_output_arg_writes_nothing():
    assert cpu_wrap.side_path(["router", "in.kicad_pcb", "out.kicad_pcb"]) is None
    assert cpu_wrap.side_path(["r", "x/s0/routed.kicad_pcb"]) == Path("x/s0/cpu.json")


def test_preflight_refuses_two_runs_of_one_id(tmp_path):
    spec = tmp_path / "a.json"
    spec.write_text(json.dumps({"id": "aa-test-dup-id", "command": ["true"], "seeds": [0]}))
    rel = aa_runs.git("rev-parse", "--short=7", "HEAD")
    plan = {"name": "t", "release_commit": rel, "worktree": "runs/wt/aa-test-nonexistent", "record": "x.json",
            "runs": [{"spec": str(spec), "suite": "smoke", "router_commit": rel},
                     {"spec": str(spec), "suite": "smoke", "router_commit": rel}]}
    problems, runs = aa_runs.preflight(plan)
    assert any("two runs of aa-test-dup-id" in p for p in problems)
    assert len(runs) == 2 and runs[0]["dest"].endswith("aa-test-dup-id/smoke")


def test_preflight_flags_missing_spec_and_unknown_commit(tmp_path):
    rel = aa_runs.git("rev-parse", "--short=7", "HEAD")
    plan = {"name": "t", "release_commit": rel, "worktree": "runs/wt/aa-test-nonexistent", "record": "x.json",
            "runs": [{"spec": str(tmp_path / "missing.json"), "suite": "smoke", "router_commit": rel}]}
    problems, _ = aa_runs.preflight(plan)
    assert any("missing" in p for p in problems)
    plan["release_commit"] = "0000000"
    problems, _ = aa_runs.preflight(plan)
    assert problems == ["release commit 0000000 unknown"]
