"""Two aa_runs plans side by side in one tools/gpu-run job (disjoint cpus in each plan).

  tools/gpu-run <name> uv run python eval/jobs/two_runs.py <plan1.json> <plan2.json>
Exit 1 if either fails. Orchestration only; not part of the scored evaluator.
"""
import subprocess
import sys

ps = [subprocess.Popen(["uv", "run", "python", "eval/jobs/aa_runs.py", p]) for p in sys.argv[1:]]
rc = [p.wait() for p in ps]
print("rc", rc)
sys.exit(1 if any(rc) else 0)
