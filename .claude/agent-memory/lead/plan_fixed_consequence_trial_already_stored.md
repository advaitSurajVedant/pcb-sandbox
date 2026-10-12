---
name: plan-fixed-consequence-trial-already-stored
description: PLAN that was to issue a routed trial fixed as a word's consequence and found the trial's first route already stored by an older bead (540 s pin routes, pcb-0m6o) - how to find such a run before fixing a consequence, how to read it and write the departure, and what to order instead
metadata:
  type: feedback
---

Before a PLAN fixes a routed trial as the consequence of a word (and again before it issues one), look for a stored
run of that very trial. `bd search` matches titles only, so it is not enough.

**Why:** PLAN c20261012-053748 fixed "TIME-BOUND -> a 540 s routed trial of the pin, two routes each" and wrote
"nobody has read whether more routing time would close it". pcb-0m6o (closed the evening before, word TIME-PARTLY)
had routed exactly that on the same placements (sha256 equal). I found it at PLAN c20261012-064746 only because
`rg budget_s scripts/` (looking for the pin's time split) printed scripts/pool_time.py's docstring. The miss cost a
builder [measure] step (pcb-1kwl) whose log projection (.0131) was six times what the stored routes show (+.0021).

**How to apply:**
- Search in this order, one call: `rg -n '<the trial's setting, e.g. 540|budget_s>' scripts/*.py | head` (docstrings
  name the bead and the question), `ls runs/builder | rg '<keyword>'`, `rg -o '.{150}<keyword>.{300}' comms/plans/methods.md`
  (ledger notes hold each closed measure's word and its fixed consequence).
- When the trial is stored: read it by the fixed word's own quantity under 3 readings (mean of the base samples,
  the smaller of a and b, the best sample), print what a second route would need for the word against the spread
  seen between routes (here .6275 against about .23), and decide. Not ordering the rest is a DEPARTURE: say so, with
  "my miss", in Next, in a History line and in the handoff; tell the REVIEW which Now sentence is stale.
- A projection from a log's late rate is no substitute for a routed sample: inside the longer run, compare the
  unrouted count at the short run's cut time with the count at the stop (budget 540 gave Freerouting 336 to 368 s
  against 204, not 240 more).
- What to order instead: a second stored-file comparison usually names it. The first line of router.log is JSON:
  `legalize.deleted` and `legalize.history[].errors`; under the human placement the same file is at
  runs/builder/pool-ref-route/<board>/r1/wd/router.log. Equal delete counts under both placements = the router's
  loss, not the placer's (kitspace_120 590 / 582 against 522), so the measure goes to the router side (fresh routes
  of both sides, flag off and on, by one wrapper; no line).
- Two no-method-step PLANs in a row on the active line: write in Next what the next PLAN does if the third names
  no target either (say it to the human with the numbers), so measures with no line do not hide a stalled line.

**Traps (each cost a call):** a heredoc that holds quotes and braces is refused, and so is a `( a; b )` group: Write
a .py at once and call bd through subprocess list args. STATUS split on "\n" has one more element than `wc -l`.

**Cost:** about $2.4 of $4, 19 calls. go.py did the bd create, STATUS, ledger, handoff and checklist in one run.

Related: [[plan-end-block-at-step1-and-yardstick-legality]], [[plan-best-near-suite-ceiling]],
[[review-sum-word-from-stored-logs-and-run1-of-3]], [[plan-issue-fixed-trial-count-condition-on-pipeline-placement]].
