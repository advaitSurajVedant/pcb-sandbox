---
name: review-registered-fix-time-cause-and-run-minutes-vs-step-limit
description: REVIEW of a default-off fix version registered by my own R-rules beside a Referee step-0 ruling with points "for the lead to overrule"; a run I ordered "one per step" that does not fit the 90-minute step
metadata:
  type: feedback
---

REVIEW c20261012-130027 (pcb-no12 registered fr-keepout-v23; pcb-n4o3 step 0, a tree ruling). What to repeat and what to avoid.

- I ordered "3 runs, one per step" for a search on a suite without adding up the run's minutes. The Referee's estimate from stored seconds: 85 to 95 min, over the 90-minute step ([[plan-two-foreground-routing-steps]] already held the limit).
  **Why:** a search adds its own budget (up to 275 s a board) before the suite's router runs again, so the placement version's 42-minute run was no guide.
  **How to apply:** at the PLAN that orders a run, sum per wave (slowest board's stored route seconds + the candidate's own budget) and compare with 90 min less 15; over it, order two steps a run and say at which wave the first ends.
- A rule that adds obstacles to a deadline-bound stage can cost through TIME, not through blocked cells. My guess at the over-blocking term was wrong; the builder's table had a "grid call seconds" column that named it.
  **How to apply:** when a spec asks "which term makes a board worse" in a stage with a deadline, ask for the stage's seconds and the count of tries beside the open count, and name "time" as one expected word.
- Recount of an ON/OFF table: give the rule's letter (better of ON against worse of OFF) and a stricter reading (every ON sample against the best OFF sample, the stored one included) side by side; the letter decides, the stricter one goes under NOT CHECKED with the suite the board is in (a place-suite board enters no score while the pin stands).
- A load condition missed upward on a run that still passed is accepted: load can only cost a routed run. Missed on a run that failed, it would void the fail.
- "For the lead to overrule" points: answer each one by name in a note on the task (`bd note <id> --file`), the STATUS REVIEW line and the ledger note, with my own one-call check of the claim the ruling rests on (here: rg for router imports under eval/ = 0; which tree each executed part comes from).
- Edits to the ledger and STATUS by one Python script with every anchor asserted, dry run first, `--write` second: 2 calls for 9 edits and an archive append. Bash refuses `for` loops with a variable and heredocs holding braces and quotes: Write the script file.
