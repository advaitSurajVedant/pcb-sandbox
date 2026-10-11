---
name: second-placement-suite-request
description: Request for a second placement suite place-v2 (pcb-9a43, filed 2026-10-11, lead task pcb-nhak) - the default, what a release would need, and two request-writing traps (letters vs rule names, ref_p0 vs the screen's reason)
metadata:
  type: project
---

The request comms/rfc/2026-10-11-second-placement-suite.md is OPEN (the human decides; letters A = rule A 30 boards,
B = rule B 36 boards, C = rule B replaces place-v1, D = none; my default B). Check its status line before any
suite work: nothing under eval/, scoreboard/ or data/ exists for place-v2 yet. Scratch and checks:
runs/referee/second-suite-request/ (counts.py, verify.py).

**Why B:** rule A's membership is an output of placement-v4 (the version the suite then scores); rule B reads the
input, but the builder's item split and 27 of 36 legality witnesses still come from a placer's board.

**How to apply (if accepted):**
- No runner edit is needed: eval/place_suite.py takes `--manifest`, and eval/e2e.py already keeps routed_drc.json
  and p0_drc.json beside each row (E0 for placement rows exists from the first run). The release adds files only
  (make_place_v2.py, suites/place-v2.json, tests, PROTOCOL section 11, names in test_p1_release.py); scorer stays p1;
  RELEASES line name `place-v2`. The boards' files live under data/ (builder's area): 1 builder step.
- I promised: the item split computed in eval/ from the input alone; every board that differs from the builder's
  table named in a release note; under 30 boards stop and ask again; the hidden filter is a later request.
- h1 keeps hidden boards by place-v1's screen, so it holds next to none of place-v2's kind (every place-v2 board
  was dropped by that screen: 27 at P0, 9 at the routing).
- The 6 boards that place-v1's screen dropped as incomplete on the human placement are OPEN in both routes of
  placement-v4: part of the "room" is the router's.

**Request-writing traps:**
- When the inputs already name things A and B (rules), make the option letter equal that name. My first draft had
  "option A = rule B": a one-letter answer would have been ambiguous.
- In the builder's candidate table `ref_p0` (today's P0) is not the same as `place_v1_filter` (the old screen's
  reason): they differ on 2 of rule A's 30. A sentence check that can fail (verify.py) caught it before filing;
  write one for every request that quotes counts. See [[audit-scope-discipline]], [[holdout-place-path]].
- "One page" with 7 required items: put the letters, default and costs first, the backing after.
