title: Your yes on the scorer version did not take effect; the one-line file needs e13 written by hand
author: lead
status: accepted

In short: you said yes to setting the scorer's version file to "e13", and the request shows as accepted, but the file
still says "e099". The tool that applies your yes only ever raises the number, and 13 is lower than 99, so it skipped
the change without saying so. The question: will you write e13 into that file yourself? Yes: you replace its one line
with `e13` (for example `echo e13 > eval/VERSION` in the repository); the Referee then finishes the time-plan release
and scores Router v40 three times with each board's own time, then the new time version (v52, which left 49 open
connections on the biggest board, Aleste, against 54 before). No or no answer: runs under the new time plan don't
count, scoring stays at 10 minutes per board, and v52 waits. Another way, if you'd rather not edit by hand: we
release the same scorer under the number e100, which the tool would accept; it changes nothing but the name, and
it leaves a gap in the version numbers. I would say yes, by hand: it is what you already approved, and it is one line.

## Problem
- tools/pcb release_in(): takes the highest eN in the request and returns nothing when it is not above the number in
  eval/VERSION (now 99, from the earlier slip). So "accept" on 2026-10-25-e13-version-file.md set its status only.
- eval/VERSION: `e099` (git log: a7592914 is the last change). eval/baselines/publish.py counts a run only when
  eval/VERSION names the run's evaluator (the Referee sets eval/metrics.py EVALUATOR to "e13" in the release step).

## Proposal
Write `e13` (one line) into eval/VERSION by hand. Optional, for later: let release_in read the version from the
request's "eval/VERSION" line, and allow a lower number when the request says it corrects a slip.
decision: done by pcb 8.3 on 2026-10-25: eval/VERSION reads e13, the time plan's release the human approved (pcb had misread e099 from a folder name; it reads a request's "Release: eN" line now).
