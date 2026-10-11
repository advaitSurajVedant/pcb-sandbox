---
name: plan-referee-step-never-ran-and-load-burst
description: PLAN after a run that ended before the Referee's launch step, with a load burst at the cycle's start and the dashboard rules v2 for [human] lines - what to reuse, what to search before ordering a router "why" measure, how to keep STATUS at 60 lines
metadata:
  type: feedback
---

When the run ends after the builder's step, the Referee's launch bead is still ready and still right: add a note,
do not rewrite it; recount the builder's table myself (no REVIEW ran) and give the builder a stored-files measure.

**Why:** PLAN c20261011-141944 (about $2.4 of $4, 30 calls). Three things cost calls or nearly went wrong:
(1) I was about to order "what happens to the connections Freerouting leaves in the fallback" and it was already
measured (pcb-sw8s: REACH 3 of 42); `bd search "Freerouting stops"` found nothing, the single words "fallback" and
"island" found it, and the Risks bullet said it too. (2) uptime read 1.12 at my first call and load.tsv 50.77 one
minute later with no job live: seen only because I ran uptime again beside `bd create`. (3) CLAUDE.md's dashboard
rules v2 (797e201) want each [human] line in plain words with options, costs, my pick and "if you don't answer",
one question per line: three such lines did not fit beside the 60-line cap.

**How to apply:**
- Before a builder [measure] on the router: `bd search <one word> --status all` for 2 or 3 single words, and
  `sed -n '44,56p' STATUS.md` cut to 170 characters (the Risks heads are the cheapest index of what is known).
- A new hypothesis from one count: `rg -c "\(zone" <stored routed board>` (no output = 0) is allowed on a board file.
- Spec of a class table: classes with "first match wins", a NO-REFERENCE class, the cluster word's thresholds
  (half of the connections AND half of the boards), reach beside the Gain rule's number, "already measured, do
  not repeat" with the bead ids.
- Load: uptime in the first call and again before the notes; a burst = a note on the launch bead (up to 8
  readings over 12 minutes, two under 2 a minute apart before the plumbing AND before the launch, else no launch
  and the next Referee bead in the same step) + a [human] line; witnesses are the REVIEW's.
- One STATUS line per extra [human] line: in apply.py merge two same-topic Risks bullets (assert each one's first
  words, join with " ALSO, <topic>: "), never drop a blank line; assert 60 lines and 4 headings before the cp.
- Do not write "asked since <time>" or "with nothing of ours running" for a window I did not check: I cut both.
- A compound Bash call with several rg patterns holding parens and brackets is refused; one rg per call with
  `-e` patterns passes. RFC files here have no markdown headings (problem: / proposal: blocks): rg the option
  letters with `-e "^  [A-D][ .:)]"`, then Read 25 lines.
- See [[plan-nothing-changed-builder-routes-before-launch]], [[plan-gate3-hidden-test-beside-builder-routing]],
  [[load-beside-verdict-job]].
