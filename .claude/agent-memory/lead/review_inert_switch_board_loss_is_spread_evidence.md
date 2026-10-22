---
name: review-inert-switch-board-loss-is-spread-evidence
description: REVIEW - a fast-loop board the new switch skipped (log "skipped ...") ran the champion's code, so its loss is spread; feed it to the other line's spread check and pre-rule clause (a) for the next read
metadata:
  type: feedback
---
When a builder's fast loop fails a submit rule's "no clean board lost" clause on boards the switch logged as skipped,
those boards ran the base version's code unchanged: the loss is run-to-run spread, not the switch.

**Why:** tidy-small step 6 (10-22): clause (a) failed on 4_digit_hex_display and Horticulture_Light_EQ, both "skipped
pads>120"; Horticulture (1 open) was also the board a parked line's reopen check (pcb-f1t0) was testing for spread.

**How to apply:** (1) append the row as an informational data point to the other line's spread-check bead (does not
override its pre-ruled read); (2) pre-rule, before the next read's rows, that (a) counts only boards the switch acted
on. Related: [[review-park-on-one-board-loss-split-spread-from-stored-upstream]].
