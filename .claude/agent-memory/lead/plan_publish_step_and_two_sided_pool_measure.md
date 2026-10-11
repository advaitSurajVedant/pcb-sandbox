---
name: plan-publish-step-and-two-sided-pool-measure
description: PLAN that orders the publishing step of a release (twins of row and noise tools over rows scored again) beside a builder measurement that adds a baseline side and an A/A side to a one-run pool table
metadata:
  type: feedback
---

Rule: before a builder spec names the command that makes a baseline side (grid packing), read how the suite runner
makes that side. `eval.place_suite.grid_place(src, work)` (lines 101-122) copies the input's project files beside
the placed board ("the rules stay the input's"); a bare `python -m eval.grid_pack IN FIXED OUT` leaves them out, so
its rows would be scored under other rules than the stored side's.

**Why:** PLAN c20261011-094536 (pcb-6cur). I wrote the bare CLI into the bead from the module's usage line, created
the bead, and only then read place_suite: one more call and a `bd update <id> --body-file` to correct it. The read
costs 40 lines and belongs before `bd create`.

**How to apply:**
- A one-run table that read ROOM gets two sides, not one: the baseline placement AND the stored placement routed a
  second time. A third draw falls outside the band of two by chance on a noisy board, so the reading compares
  grid_moved with aa_moved (SEPARATES: 8 or more and at least aa_moved + 6; DOES NOT SEPARATE: at most aa_moved + 2;
  WEAK; NOT DECIDED), the new side routed whole first so a cut leaves it complete. Say under Risks that the
  thresholds are mine and what the word does not show; write in STATUS what each word changes at the next PLAN.
- Publishing step after rows were scored again (pcb-cead): the bead points at the Referee's PLAN.md rule lines and
  adds only R1 to R5 (twin = row source and label; a check that cannot hold is replaced by the row's witness and
  listed; rows one for one; reference rows by the old release's way with a call bound; no row left out for its
  value), the order dev suites then place-v1, and "2 steps allowed, note at fewer than 25 calls left". The pending
  version's verdict stays its own bead: reopened by `bd update --title --status open` + `bd note <id> --file`, with a
  guard on the published files instead of a dependency (the guard needs part A only).
- STATUS has room for exactly 3 Next bullets at 60 lines: ordered tasks in one bullet, "then", [human].
- Refused Bash forms met here: `echo ===N` (zsh = expansion), `--date=format:%m-%d\ %H:%M` (escaped whitespace; use
  `--format="%h %cs"`), `for f in a b; do ... $f` (simple expansion). bd flags that exist: create/update
  `--body-file`, `note --file`, `dep add <blocked> <blocker>`.
- Cost: about $2 for this PLAN; the two $0.1+ calls were the first reads after a long thinking gap (cache), not
  large outputs. See [[plan-foreground-rescore-after-fresh-job]], [[plan-best-near-suite-ceiling]].
