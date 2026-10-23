---
name: review-late-gain-on-parked-line-active-at-plateau
description: REVIEW rule when a parked line's version is confirmed a gain only after many later steps (re-bar) - set ACTIVE at PLATEAU with a 6-step cluster window
metadata:
  type: feedback
---
When a version on a parked line becomes a confirmed gain late (e.g. after a re-bar), count the line's builder steps
since that version's build; at 6 or more, set the line ACTIVE at PLATEAU (not a fresh window): name the failure
cluster from the new champion's near boards (0 counted errors, 1-5 opens in every run; a large one alone = gain),
give it a 6-step cluster window with a park clause, re-point the open next-step bead by note, close moot screens.

**Why:** v40 confirmed 2026-10-22 (pcb-d5az) after 10 more steps on the line (35, 39-40, 44-50); program.md's plateau
rule then asks for a cluster or a park, and Never idle would reopen it anyway.

**How to apply:** at REVIEW, ledger row + GAIN/PLATEAU History line in the same edit; PLAN adds the placement pin move
to the new router champion (measuring, under the cap). See [[review-poll-only-builder-step-counts-on-line]].
