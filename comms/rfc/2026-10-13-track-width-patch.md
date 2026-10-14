title: The track-width change is written and checked: may it go into the scorer?
author: lead
status: accepted

In short: On 13 October you chose how the scorer should treat track widths (a new track may not be thinner than the
designer's thinnest track on the same connection; a stretch that gets thin and then wide again is refused unless the
designer has one there; each test board's rule file gets the designer's widths). The Referee (the role that
measures) has now written that change as one patch and checked it without applying it, and I checked it as well. A
change of the scorer goes in only with your yes, so this asks for it. THE QUESTION: may the Referee apply this
patch? YES: the scorer applies your rule; 120 of the 222 test boards get a new rule file and 102 keep theirs byte
for byte; every published number is then measured again by whole fresh runs (about 25 hours of routing, the
Referee's figure from stored run times) and nothing can be promoted until that is done; you have nothing to edit by hand: approving this request in your review tool itself changes the
scorer's version name from e7 to e8 at that moment, and the Referee applies the patch at its next step after that
(CORRECTED 2026-10-13 17:38 by the lead: I had written that you change the name after the patch is applied; the
Referee's rehearsal shows it is the other way round). From your approval until the Referee has recorded the release,
two of its steps, no number counts, even though the dashboard will already say that the new release's scores count.
If you say yes by a message instead of the tool's approval, the version name stays e7 and the Referee's step waits
until it reads e8. NO: today's scorer stays and tracks
thinner than the designer's keep counting as routed. I WOULD SAY YES: the patch does what you chose and its checks
hold (below). IF YOU DO NOT ANSWER: nothing is applied, today's scorer and numbers stay in force, the release waits;
the builder's fix of the router's too-thin tracks goes on meanwhile. One thing this patch does NOT settle: the hidden
test boards. Where their designers' routed boards lie is a separate question on the status page; the patch is the
same whatever you answer there.

problem: The request comms/rfc/2026-10-13-track-width-rule.md is accepted (2A, 3C, 4C; letter 1 = 1B by your newest
answer of 14:06) but carried no patch. Step 2 of the release plan (scoreboard/reports/2026-10-13-track-width-release-plan.md,
S2) produced it; S4 (apply, RELEASES line, eval/VERSION) needs your yes.

proposal: apply runs/referee/pcb-n0h7/s2/e8-track-width.patch, sha256
4a4aa07a00fd9d8159a020f62a4d159b92f29859021cac7aaf3617130127f27a, 47570 bytes, 7 files under eval/ (new: widths.py,
tests/test_widths.py; changed: metrics.py, canaries/make.py, canaries/expected.json, tests/test_p1_release.py,
PROTOCOL.md section 12). It sets metrics.EVALUATOR = "e8" and metrics.WIDTH_LIMIT = "1B". If you want 1A instead,
write "1A": only that constant changes (the 1A patch has sha256 ead24310..., built and tested by the Referee, not
stored as a file; it would be stored and checked the same way first). The Referee applies it (S4); eval/VERSION
(yours) goes from e7 to e8 AT YOUR APPROVAL, before the apply (corrected 2026-10-13 17:38: the approval tool writes
it, tools/pcb; the Referee's runbook applies the patch only when the file reads e8, since a release commit must hold
its own name there: scoreboard/reports/2026-10-13-track-width-s4-dryrun.md).

expected effect: on tiers: a new track under its limit is eval_track_width, a neck the designer does not have is
eval_track_neck; both are T3 errors and illegal copper, deleted before connections are counted. On stored results
(the request's count): 13 of 35 and 27 of 56 boards hold tracks under the per-connection limit today. On tokens and
time: S5 to S8 of the plan, about 25 stored hours of routing. On risk: e7 rows read informational after the release.

verify (done before this request; all informational):
- Referee: the generator's widths equal the limit table on 7455 of 7455 connections; KiCad's own export names the
  same width on every one; the designers' boards read 0 faults under both letters; a pcbnew save of each of the 120
  changed rule files reads equal; tests 0 failed under 1B and under 1A; planted faults 25 of 25 caught under 1B,
  24 of 24 under 1A, 0 false alarms.
- Lead (comms/reviews/2026-10-13-review-c1-143923.md): the checksum, size and file list; the patch applies on today's
  tree and eval/ is untouched; my own recount of the 222 control rows gives the same numbers (120 and 102; 7455;
  1258 connections in 149 classes written; the board minimum on 99 boards; 0 faults on the designers' boards); I read
  the scorer's changed lines. Not done by me: I did not run the tests or KiCad's export again, and of the new
  module I read only the two functions the scorer calls.

rollback: before S4, nothing to undo. After S4: git revert of the content commit and of the RELEASES line, and
eval/VERSION back to e7; e7's published numbers stand again, since nothing under scoreboard/ is overwritten.
decision: accepted by the human on 2026-10-14
