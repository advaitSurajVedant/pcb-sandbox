---
name: e11-record-v38-prep
description: e11 recorded 10-22 (RELEASES line, guard e11_tree_rule.py sha c50c607b, 1558 files); v38 screen plan ready in runs/referee/pcb-zbd6 (gate only, not launched)
metadata:
  type: project
---
10-22 c001105 (pcb-zbd6 step 1 prep, while v37 r3 ran):
- eval/RELEASES: `e11 88a24b80 88a24b80 comms/rfc/2026-10-21-e11-release.md` (full shas). No new suite in e11.
- Guard scoreboard/tools/e11_tree_rule.py (e10 shape, no stage form); content file sha c50c607b..., 1558 files.
  At 88a24b80 itself: content e11 but no record line (identity lesson) -> gates check content at the rev, ok on main.
- test_e11_tree_rule.py; e10's working-files test now skips (newest eN = e11), as e9's did.
- v38 plan: runs/referee/pcb-zbd6/make_plan.py plan|gate; plan.json name e11-v38-r1, router b4495fb0, CPUs 8-15,24-31.
  Gate checks pending/evaluated, v38 = v37 + --power-pour, r3 worktree gone + 56 rows copied (one job per role).
NEXT: after pcb-9f4t's line_gain (re-score v37's 3 runs under e11 first only on YES), gate, then ONE bare
`tools/gpu-run e11-v38-r1 uv run python eval/jobs/aa_runs.py runs/referee/pcb-zbd6/plan.json`.
A screen under e11 needs an e11 tables/screen tool (e10_tables RELEASE = "e10" refuses e11 meta): write its rules
before v38's rows land, as a new tool importing e10_tables' tally, never an edit of the e10 one.
