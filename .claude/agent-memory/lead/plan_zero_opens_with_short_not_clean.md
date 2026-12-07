---
name: plan-zero-opens-with-short-not-clean
description: E593 avr_frs PIN-DES rows read 0 opens but 1 short each (~30 s routes); print the real row keys (shorts, P0, drc) before applying a word rule, and say in the read bead whether a short voids or uncleans a row
metadata:
  type: feedback
---
Before applying a clean-count word, print every row with its real keys (opens, shorts, P0, drc, done), not guessed ones.
**Why:** E593 (12-07) avr_frs PIN-DES looked BIG on opens (0,0,0) but each row had 1 short, so it is unclean; "Validity: 0 shorts" in the read bead could be read as void (would drop NavigationThing too). Job also ended 3 h before the 6.3 h ETA.
**How to apply:** in read beads write "shorted row = unclean, not void"; ask the Referee to name shorted nets and check the designer's own board for the same pair; recheck row count at each PLAN and undefer the read when the job is done. See [[plan-job-eta-from-row-times]].
