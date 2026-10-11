---
name: review-default-off-flags-and-new-floor
description: REVIEW of a builder step that adds default-off flags to a registered component, and of a newly published noise floor - what to check myself before writing "default off" or "gain possible"
metadata:
  type: feedback
---

"Flags default off" in a builder handoff is a claim about the registered version's output, and I check it at that REVIEW.

**Why:** REVIEW c20261010-203648 took "default off" for pcb-bsz's placer flags from the handoff. One cycle later the
builder's own item 0 found the placer at HEAD gives placement-v4's board on 32 of 34 place-v1 boards. The test
test_defaults_unchanged compared the code at HEAD with itself (defaults against the same values written out). The one
default-path change in the diff was a regrouped float sum (cx + max - min - width became cx + wn * (max - min - width),
wn 1.0), not the three causes the builder guessed. Only the Referee's archive of the registered commit kept the rows safe.

**How to apply:**
- Read `git diff -U2 <registered commit> HEAD -- <file> | cut -c 1-170 | head -190` and look for arithmetic that changed
  shape on the path every run takes; check each cause a handoff guesses against the diff (default values at both commits).
- Read the "defaults unchanged" test: which two things does it compare? Both at HEAD = no evidence.
- In the PLAN spec for such a step: done-when = the default's output sha256 equals the stored rows' sha256.placed on every
  suite board (scripts/placer_repro_check.py, about 1 min for 34 boards), before any routed table.
- A fix that restores the old arithmetic also changes the flagged path: tables made before the fix are made again.

When a floor is published ([[review-noise-floor-step]]), in the same REVIEW:
- Recount each run with one `jq -n '[inputs | {run: (input_filename | split("/")[6]), ...}] | group_by(.run)'`; the SE
  can be checked by hand from the report's per-board spreads (sqrt(2 x sum of squares) / n).
- Write what each Gain rule can still give over the line's best: what is left to 1.0 against the floor (rule 1), the
  lowest board against .10 (rule 3), clean count against the ceiling (rule 2). On place-v1 after placement-v4 only rule 2
  is reachable in practice.
- For the one board that differs between repeat runs: the three router.log records side by side (fr_final, legalize,
  reroute, fallback); a rejected stage that already differs between two runs at rest means load is not shown as the cause.

Ledger and STATUS mechanics that worked: a ledger row by column with
`jq -R -r 'select(startswith("| placement")) | split("|") | map(.[0:620]) | ...'` (no pipe); Read with limit 2 is enough
for Edit; notes go in by an Edit on the "### <line>" heading; Edits first, then head / sed -n / cat of part files and cp.
