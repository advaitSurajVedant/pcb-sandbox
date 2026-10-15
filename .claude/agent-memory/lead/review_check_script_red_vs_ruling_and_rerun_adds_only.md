---
name: review-check-script-red-vs-ruling-and-rerun-adds-only
description: REVIEW: a Referee check script's own "not_allowed" can be stricter than the ruling (diff the files yourself); a completion rerun must only add entries
metadata:
  type: feedback
---
A Referee freeze script listed the 3 changed boards as "not_allowed" because it expected only one file to move, while
the ruling allowed two summary keys in a second file. My own key-level diff against the step's backup settled it in one
call (REVIEW c20261015-011624). Read a red flag in a Referee's json against the ruling's words, not the script's.

A scorer "rerun to complete a capped report" moved a required join on a board whose type was not really capped
(199 used for clearance, KiCad's limit may be 499). Rule written as R10: fire only at the real per-type limit, and the
rerun only ADDS entries not in the first report (never replaces), so a rerun that finds nothing leaves the row as it was.

**Why:** a tiled rerun can report the same violation with other item pairs; replacing the list changes pruning and T2.
**How to apply:** any ruling on a "rerun / complete / merge" step in the scorer: union-only plus an unchanged-row check
on a board where the rerun should find nothing. Related: [[review-designer-copper-control-through-full-scorer]].
