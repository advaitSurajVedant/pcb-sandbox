---
name: hidden-test-planning
description: Planning a tools/holdout run (hidden test) - sides must be committed spec files, the driver does not wait for it, order routing before the launch step
metadata:
  type: project
---

Facts read on 2026-10-10 (PLAN c062026) before the first real hidden-test run (pcb-t4e, v21 against v16):
- A side is `<spec path>@<commit>`, read with `git show` (eval/holdout.py resolve). A spec under runs/ (the A/A job's copy, command through runs/aa-tools/cpu_wrap.py) cannot be a side. Use router/candidates/<line>.json@<router commit> and read both versions with `git show <commit>:<path> | jq '{id, version, command}'` in the same PLAN.
- Plumbing comes first after any commit under eval/ (count with `git log --oneline <last holdout.py commit>..HEAD -- eval`). `git diff --name-status <release commit> HEAD -- eval` shows whether release files were modified or only files added.
- Harness: 4 routes at a time on the referee cores (0-7,16-23), a board's two sides back to back in alternating order, 300 s each. Run time NOT measured yet (my estimate 2.5 to 9 h): write the measured time here when the first run ends.
- tools/cycle.py job-wait reads runs/jobs (gpu-run) only: the driver never waits for a tools/holdout job, so cycles run beside it (RFC pcb-a2u open).
- First launch, 2026-10-10 06:40:18 (run promote-fr-keepout-v21-20261010-064018, 209 boards): the decision name takes lowercase letters, digits, . _ - only, so `promote-<line>@v<N>` is refused (exit 64, nothing started, no run used); write `promote-<line>-v<N>` in the spec. The launch step (release check, plumbing 69 s on 3 boards with 4 polls, launch, notes) took the Referee 42 tool calls: budget 45, not 25. Load beside the run with nothing else routing: about 5 (6.61/4.16/2.92 at 06:42:59, 5.31/5.18/3.63 at 06:46:47). The Referee's pgrep sees only its own namespace: "nothing else routes" can rest only on step order and load.
- The lead cannot poll it (tools/holdout is the Referee's): REVIEW reads the note lines on the bead.

**Why:** the Referee's own task text named a runs/ spec that the harness cannot read; one run per decision and 4 a month, so a failed launch or a disturbed run is costly.
**How to apply:** at the PLAN that orders a hidden test: check the sides and the plumbing need, make the bead the Referee's only in_progress one, snooze routing beads (bd defer --until=+6h), and give the builder its routing in the launch cycle, foreground only, since its step comes before the Referee's. The builder cannot call tools/holdout: its routing gate reads note lines on the Referee's bead ("HIDDEN TEST LAUNCHED" / "HIDDEN TEST ANSWERED"). While the run is live: no-routing tasks only. Related: [[gap-between-verdict-jobs]], [[load-beside-verdict-job]].
