---
name: plan-stopped-step-default-fix
description: PLAN after a step stopped because a component's default no longer reproduces the registered version - how to write the fix step, order the Referee queue, and the Bash forms that pass
metadata:
  type: feedback
---

When a builder step stops at "default at HEAD is not the registered version" and offers options, choose the fix in the component and write it as item 0 of the same bead (one builder run, counted on the bead's line).

**Why:** PLAN c20261010-232946 (pcb-bq5 step 1d): a second placer copy or an accepted 32 of 34 would have left the registration (all 34 boards) on a state 0 that is not placement-v4; the earlier test compared HEAD with itself (see [[review-default-off-flags-and-new-floor]]).

**How to apply:**
- Item 0 names the first try from my own diff read (`git diff -U2 <registered commit> HEAD -- <file> | rg -n -B3 -A3 '<symbol>'`, old and new line quoted in the spec, marked "a read, not shown"), then a bounded list of further one-change tries (the builder's guesses), the repro script after each, STOP after the list.
- The edit ban on the component is lifted for item 0 only; the test compares with stored hashes copied under tests/data/ (runs/ is not in git) and must be shown to fail with the fix taken out.
- Say in the spec that numbers measured with the broken default (the other flag's side) are expectations, and which later item measures them again.
- Referee queue: a deferred bar-publication step stays behind an open [measure] whose item counts the stored rows of that bar (rg the [measure] bead's spec for the run names before writing that note); a gate verdict with a margin the defect cannot flip gets its own no-routing bead now, one priority lower.
- Bash forms: awk needs approval (use `sed -n 'Np' f | cut -d'|' -fA-B | cut -c1-N` for a ledger row's columns); a redirect to "$TMPDIR/..." is refused (write under runs/lead/<plan>/); "${n}" in a for loop is refused; bd update and bd create take --body-file; a bead description comes out line by line with `bd show <id> --json | jq -r '.[0].description'` (one paragraph per line, so head/sed ranges + part files rebuild it).
- STATUS at 60 lines with a 7-line Next: the new Next has 7 lines at most.
