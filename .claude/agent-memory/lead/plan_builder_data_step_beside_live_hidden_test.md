---
name: plan-builder-data-step-beside-live-hidden-test
description: PLAN while a hidden-test job is live, the exploring line's block has just ended and the active line waits at its gate - the builder's step is the data step of a suite the human already accepted; how to find its inputs and order
metadata:
  type: feedback
---

When every method line waits (active line at gate 3 with the hidden test running, exploring block ended by its own
rule, suite at its ceiling), give the builder the data step of the accepted suite work, not a method step.

**Why:** PLAN c20261011-180018 (letter B = place-v2, 36 rule-B boards). The last PLAN had put the whole build off
"because its first step edits eval/"; in fact the Referee's make script READS the builder's files (manifest +
SHA256SUMS + data/boards/placement), so the builder's step comes first and touches no eval/ file. About $2.3, 22 calls.

**How to apply:**
- Find the build order from the first suite: head of eval/make_place_v1.py (its "Inputs" lines name the builder's
  files), scripts/place_v1_build.py and place_v1_verify.py, `jq -c '.boards[0]'` of both manifests, and a look.py by
  Write that counts the new ids against existing folders (0 of 36 under data/boards/placement, 36 of 36 under
  runs/builder/pl and pool-v2).
- Spec parts that carried it: item 0 = source path of every board + ONE board through convert() and finish() with a
  named fallback (scripts/place_canon.py) if the eval import is refused; a repeat check on 2 boards; fresh files
  compared with the files the stored tables used; words with fixed consequences (BUILT-36 / BUILT-DIFFERS /
  NOT-BUILT = no manifest and nothing partial left); "do not replace a failed board"; old suite's SUMS verified.
- Beside a live hidden-test job: no routing, no placer, at most 4 pcbnew at once on CPUs 8-15,24-31 (taskset).
- An in-progress Referee bead can carry a "then do <bead>" line that names a closed bead (pcb-z8hh named pcb-fq8p):
  `bd show <id> | rg -n -i 'then do|running'` and void it by a note before the cycle.
- Refused Bash: a while-read loop with a variable and arithmetic ("Contains simple_expansion"): look.py by Write.
- STATUS Next = header + ONE bullet + the kept answer lines (15 lines): apply.py replaces 2 lines by index and one
  reply sentence by exact match with asserts. See [[plan-after-human-answers-all-lines]], [[hidden-test-planning]].
