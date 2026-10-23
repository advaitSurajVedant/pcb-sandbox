---
name: review-time-prerule-reads-retry-segment-not-harness-wall
description: REVIEW/PLAN - a pre-ruled time bound on a rerun-from-stored-state check must name the segment a real retry repeats; the harness process wall also repeats earlier stages
metadata:
  type: feedback
---
A pre-rule like "slowest rerun + check <= 230 s" on a harness that reruns later stages from stored state is ambiguous:
the harness process wall (260 s, pcb-oz62 PART 1, 10-22) re-did the pre-Freerouting stages, while the part a real
in-process retry repeats (fallback + dangling + 0.6 s check) took 15-30 s. The builder read the segment and said GO;
I accepted it, and fixed the NEXT part's guard wording by an appended bead note (guard = 1.5 x the first try's own
measured segment + 60 s + reserve), since that guard quoted "the slowest 1c rerun" too.

**Why:** read literally, the wall number would have failed a lever whose real cost fits 10x over, or made the
built guard never fire.

**How to apply:** when speccing a rerun harness with a time rule, write "time the <named stages> only (per try,
in-process)" and ask for the harness wall separately as a caveat. At REVIEW, if a builder reads a segment instead
of the wall, check the segment is exactly what a retry repeats, then re-word any later clause that quotes the
same number. Related: [[plan-time-share-arithmetic-then-park-and-wait]].
