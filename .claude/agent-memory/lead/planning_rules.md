---
name: planning-rules
description: Lead planning lessons: where generated boards go given role write areas, and what to check before re-planning
metadata:
  type: project
---
- Synthetic/generated boards: builder has no gen/ write area, so code goes in scripts/synth/ and outputs in the
  git-ignored data/boards/ (data/synth/ is NOT ignored). Same manifest as real boards, distinct `family`.
- Before re-planning with no new handoffs or reports, check `git log -- program.md` since the last plan. Human edits
  there (fab rules, budgets) are what unblock new tasks; otherwise keep the existing tasks and don't add more.

**Why:** 2026-10-07 plan #2: the only new input was the program.md fab rules, and they unblocked pcb-0b8.
**How to apply:** use when writing data/generator specs or deciding whether a PLAN should create tasks. See [[env-facts-for-planning]].
