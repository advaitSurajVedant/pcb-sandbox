---
name: planning-rules
description: Lead planning lessons: where generated boards go, what to check before re-planning, stale "run in progress" notes, long eval runs, orphaned agent commit hashes
metadata:
  type: project
---
- Synthetic/generated boards: builder has no gen/ write area, so code goes in scripts/synth/ and outputs in the
  git-ignored data/boards/ (data/synth/ is NOT ignored). Same manifest as real boards, distinct `family`.
- Before re-planning with no new handoffs or reports, check `git log -- program.md` since the last plan. Human edits
  there (fab rules, budgets) are what unblock new tasks; otherwise keep the existing tasks and don't add more.
- A task note saying "run in progress" can be stale: check that its runs/ output dir exists. Bash background jobs
  die when the session ends, and tools/gpu-run is for GPU jobs only. Size long eval runs to fit one session (look
  at the runtimes in an earlier results.jsonl) or ask for a detached CPU runner by RFC.

- Suite families must be disjoint (smoke vs dev vs test). smoke-v1 uses the KiCad demos, so the demos can't feed
  dev: board-collection specs must target new families (synthetic, GitHub repos), and count toward dev's ~200.
- After the human accepts an RFC, record its convention changes as an ADR in docs/decisions/ the same PLAN.
- In REVIEW, check that commit hashes cited by eval/RELEASES, baselines or reports are on a branch
  (`git branch --contains <h>`): tools/cycle.py soft-resets agent commits into one cycle commit, so agent-made
  hashes survive only in the reflog (found 2026-10-07: e1 release 9b30057; RFC pcb-g8n). Compare trees instead.

**Why:** 2026-10-07 plan #2: the only new input was the program.md fab rules, and they unblocked pcb-0b8.
**How to apply:** use when writing data/generator specs or deciding whether a PLAN should create tasks. See [[env-facts-for-planning]].
