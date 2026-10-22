---
name: review-closer-to-designer-one-sided-for-owner-reduce-numbers
description: REVIEW - a "closer to the designer, worse on none" gain rule reads a lever as worse when it overshoots below the designer on a number the owner asked to reduce (vias); rule it one-sided in the staging bead before the Referee looks
metadata:
  type: feedback
---

A two-sided "closer to the designer's board" rule calls a version WORSE when it goes below the designer on a number
the owner explicitly asked to reduce (tidy-small, 2026-10-22: the via pass read 4 closer | 8 further on vias, "further"
mostly = fewer vias than the designer).

**Why:** the owner's request said "fewer vias", and CLAUDE.md ranks fewer vias better; a symmetric reading would block
the line's best lever on a wording artifact.

**How to apply:** when a builder table shows "further" because of an overshoot past the designer, check the owner's
own words for that number. If they asked for less of it, rule it one-sided (deficit = max(0, ours - designer)) in the
Referee's staging bead BEFORE its pick/gain step looks at rows, report both readings, and tell the owner in a
[human] line with "No answer needed" and a one-phrase veto. Leave numbers the owner didn't name two-sided.
Related: [[plan-human-tidiness-on-saturated-band-new-line-and-decide-rfc]].

- 2026-10-22 REVIEW c082316: same for a number the owner asked to have MORE of (m4 one direction per layer; ours more axis-aligned than designers): one-sided the other way, max(0, designer - x). Tidy gain domain ruled per size band (closer on >=2 in one band, worse in no band): a small-only switch needs 13 of 25, not 22 of 43. Both offered to the owner with a veto word in the [human] line.
