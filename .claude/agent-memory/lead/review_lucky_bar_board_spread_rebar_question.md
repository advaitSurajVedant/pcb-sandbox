---
name: review-lucky-bar-board-spread-rebar-question
description: REVIEW, every line parked and a reopen check reads "spread" on a bar board the champion cleaned 3/3 → WAITING FOR OWNER with a re-bar option (bar = all 6 runs, rule fixed first), not another builder rerun
metadata:
  type: feedback
---
When a version loses only one bar board, a reopen check finds the loss is run-to-run spread, and the builder flags "0/N vs 3/3 is odd", don't order another builder rerun of the champion. First check the stored evidence already on file (pcb-f1t0: v37's setting from stored state 1/3; byte-compare the run inputs with a runs/lead script). If it reads spread, the gain rule (no excusal) blocks the version until the bar is re-measured, and re-measuring needs the owner's word (scorer frozen). Ask once as WAITING FOR OWNER: (A) re-bar the champion with 3 more runs, bar = boards clean in all 6, rule fixed before the runs, the candidate re-read on its stored runs; (B) a new idea.
**Why:** v40 (45 vs 43 clean in every run, +1 large) was blocked by Horticulture; c0u2 showed Freerouting identical in 6 runs and the open came from fallback/dangling spread (REVIEW c20261022-150204-c1).
**How to apply:** at REVIEW when the last reopen check closes "no reopen: spread" and no owner idea is unbudgeted. Count it as measuring (after the cap window frees up). Related: [[review-park-last-active-line-never-idle-to-queued-reopen]], [[plan-futile-confirm-holds-slot-no-job-stop]].
