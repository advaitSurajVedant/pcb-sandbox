---
name: plan-builder-fast-loop-via-aa-runs-plan
description: PLAN rule — a builder fast loop on suite boards needs no new job script; spec eval/jobs/aa_runs.py with a builder plan (board subsets, cpus, own ids) so code and launch fit one step
metadata:
  type: project
---
A builder fast loop on suite boards can run through the committed Referee batch runner eval/jobs/aa_runs.py with a plan
in runs/builder/... : per-run "boards" subsets, "cpus" pinning, router_commit = the builder's switch commit, specs copied
from the Referee's last spec of the base version with the new flag appended. It scores the suite's way (run_suite).

**Why:** tools/gpu-run only starts scripts under router/ or eval/ that are committed with no later changes there, so a
new hard-coded job script (bundle_ripup_fast.py style) costs a code step before the launch step (pcb-oz62 PART 3,
2026-10-22 PLAN c20261022-181333-c1).

**How to apply:** spec ids like builder-<ver>fast-rN, NEVER the Referee's future ids (<line>@vN-eX-rN: aa_runs preflight
needs targets free); release_commit = the live release's commit (copy the Referee's latest plan.json); dry run
(`--dry-run`) in its own Bash call first, then gpu-run alone; fallback = own script + 1 step only if the dry run fails.
Verify the outcome at REVIEW and update this note if the runner refused a builder plan. See [[plan-two-route-fast-loop-as-two-concurrent-jobs]].
