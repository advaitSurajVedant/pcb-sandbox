---
name: plan-mechanism-works-but-fallback-doubles-time
description: E352 ribbon cut its target class (same-bundle legs 18952->4065 mm) yet pooled fell (.066 vs .099) because 83% of wires fell back to per-wire search, 8x time, 8732 mm lost to the clock
metadata:
  type: feedback
---
A new lay mechanism can cut its target class and still lose the pooled measure when its failures fall back to the old
search: the time is paid twice and the clock eats the loss (E352 step 1, 11-04: offsets 132/766, join_fail 315,
check_fail 319, group:time 8732 mm).

**Why:** the gate read FAIL on pooled and time, but the class table showed the idea working where it applied; stopping
on the pooled number would have discarded a working mechanism.

**How to apply:** when a step fails, read (1) the target class mm, (2) the share where the new mechanism applied, (3) the
time class. If (1) moved and (2) is small, spec the next step on why it fails to apply plus seconds per part and a cap
on the fallback, not a new idea. Related: [[plan-partial-fix-shifts-class-stop-open-new]], [[plan-stage-table-needs-seconds-per-stage]].
