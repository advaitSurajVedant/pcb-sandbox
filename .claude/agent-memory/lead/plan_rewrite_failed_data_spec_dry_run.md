---
name: plan-rewrite-failed-data-spec-dry-run
description: PLAN that rewrites a builder data spec after a check of my own could not pass (place-v2 files) - dry-run every assertion of the new spec on stored files before ordering; Referee release content step ordered scratch-first beside a hidden-test job of unknown state
metadata:
  type: feedback
---

When a spec of mine ended NOT-BUILT because one of MY checks could not pass, the rewrite is ordered only after I ran
each of its assertions on the stored files myself, and the spec says so per item ("lead: 36 of 36").

**Why:** PLAN c20261011-183216 (pcb-jm6r, place-v2's 36 x 5 files). The first spec's "convert twice, hashes equal"
cost a builder step. The dry run (runs/lead/plan-183216/look.py, one JSON line, about $0.2) also caught two more
checks that could have failed for no fault of the files: "no repository shared with place-v1" (it holds: 0) and a
folder count (ls shows 35, iterdir 36: a hidden entry), and made me drop a P0-of-stored-placement check against the
fresh conversion (it may match items by the random ids). About $2.1, 12 calls.

**How to apply:**
- look.py by Write: presence of every input file per id in each folder, target folders absent, id and repository
  overlap with the first suite, the first suite's SUMS lines by own sha256, the fields the manifest will carry.
- Say what a weak witness is: "same lines in another order" is not "same structure"; it stays a witness, the word's
  rule rests on byte copies of the files the stored tables used (pl), as the first suite did.
- A departure from an accepted request's wording ("made by the frozen conversion" -> copies of the stored
  conversion) goes into the manifest's source field, the Referee's release note and the reply under the human's
  answer; so does a cost change from a decision of mine (waves instead of a job: 8 Referee steps, not 6).
- Referee release content step while the hidden-test job's state is unknown to me: ONE way of working, scratch copy
  first (as its compare-A), copy into eval/ only with green tests and no live job, else PATCH ONLY; guard table on
  the other bead's status call (closed / answered by call 20 / running); "under 30 boards stop" kept from the request.
- apply.py can run bd itself (subprocess, list args: no shell quoting), asserts on STATUS first, new_id.txt and
  bd_done.txt make a second run safe, the new bead's id is substituted into STATUS and the handoff; it also
  inserts the MEMORY.md index line. `bd create ... --body-file <spec> --silent` prints the id.
See [[plan-builder-data-step-beside-live-hidden-test]], [[review-repeat-check-mine-and-patch-copy-run]].
