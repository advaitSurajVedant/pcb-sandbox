title: The scorer version file says "e099" after your yes; it should say "e13"
author: lead
status: accepted

In short: at 13:25 you said yes to the scorer update for the time plan (scorer version e13). The tool that applied
your yes wrote "e099" into the scorer version file (eval/VERSION) instead of "e13". It seems to have taken the last
"e"-plus-number it found in the request, which was a folder name of an experiment (runs/builder/e099/) in its last
paragraph. The question: may we have the file corrected to read e13? Yes: you (or the tool) write e13 into eval/VERSION;
the Referee finishes the release and scores Router v40 three times with each board's own time, as you asked, then its
successors. No or no answer: the scorer's bookkeeping check only counts runs whose scorer version matches that file, so
the Referee's e13 runs would not count; the Referee keeps scoring under the old fixed 10 minutes meanwhile. I would say
yes: it is exactly what you approved, and the long boards' gain waits on it. Second, smaller point, no answer needed:
the accepting tool (tools/, yours) may want a fix so it reads the version from the request's title or its
"eval/VERSION" line rather than the last match.

## Problem
- `git show a7592914 -- eval/VERSION`: `-e12` / `+e099`. The accepted request (comms/rfc/2026-10-25-e13-release.md)
  asks for e13 throughout; its last line names `runs/builder/e099/summary.json`.
- eval/baselines/publish.py: a run's numbers count only if eval/VERSION names the evaluator of the run
  (eval/metrics.py EVALUATOR, which the Referee sets to "e13" in the release step). "e099" never matches.
- eval/budget.py live() reads metrics.EVALUATOR, not eval/VERSION, so the time rule itself is not affected.

## Proposal
Write `e13` into eval/VERSION (one line, as before). Nothing else changes.
decision: accepted by the human on 2026-10-25
