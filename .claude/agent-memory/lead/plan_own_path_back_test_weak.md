---
name: plan-own-path-back-test-weak
description: "Own path handed back accepted 60/60" proved nothing (E614): nothing to route, FR unrouted flag same rate on failed and found; read stored rows + fr_s before writing a SEARCH-FAILS lesson
metadata:
  type: project
---
E614 step 3 (12-09): builder called MIXED "closest SEARCH-FAILS" on own-OK 60/60. Own-path arm leaves the net's wires in, so DRC delta is 0 by construction; FR's unrouted field was 1 on 10 failed and 10 found alike (no signal). Stored fr_s showed failed nets 10-33 s v found 4-6 s, near the 30 s cap, so time was untested, not ruled out.

**Why:** a lesson "FR cannot re-find known paths" would have closed re-lay after routing for D012 on a test with no control rate.

**How to apply:** before a stop lesson from a harness diag, read the stored rows yourself: control rate of each column, and seconds v the job limit. Next step = one-input-per-arm diag (E615: 120 s, no via ban, protect + pins kept) with the found nets as control. Links [[plan-diag-measure-needs-control-rate]].
