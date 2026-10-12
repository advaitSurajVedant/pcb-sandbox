---
name: plan-stage-loss-exact-from-record-before-after
description: PLAN with no ready builder task after a [measure] word that orders no version - turn an upper bound of a router stage's loss into an exact count from the stored record's before / last batch / after fields on both suites, read the callee before fixing words around a suspicious value, and place an eval/ release between a run series and its verdict step
metadata:
  type: feedback
---

PLAN c20261012-110532 (pcb-koml, pcb-sy38). Cost about $2.7 of $4, 31 calls.

**Rule 1: the router's record splits the open count by stage, exactly.** `fallback.before`, `fallback.batches[-1].score`
and `fallback.after` are each [shorts, open, errors]. Per board: cleanup part = after[1] - last[1] (closed by the grid
fallback, deleted by its own cleanup); scorer part = row unconnected_legal - after[1]; after[1] > before[1] = the stage
made it worse (0 boards). On dev-v2 the record sits in the row itself (`candidate_info` in results.jsonl; board files
under `<board>/s0/`), on place-v2 it is the one JSON line of `<board>/router.log` (rows.jsonl). Result 2026-10-12:
dev-v2 .0118 under v22 (v21 .0110 / .0123 / .0121), place-v2 .0240 / .0246 / .0232 under placement-v4; `end_left_s`
205 to 258 s on the boards that were not `stopped`.
**Why:** my REVIEW had only an upper bound (scorer open minus last batch); the exact split took one script
(runs/lead/plan-110532/reach2.py) and showed a gain rule 3 sized board on dev-v2 (mearm-base-pcb .43), which is what
makes a frozen-line fix worth a builder step.
**How to apply:** for a stage loss, print the record's keys on one board first (raw.py: 1 call), then sum per run.
State the reach per Gain rule (rule 1 share, boards that would end fully connected, boards at .10 or more).

**Rule 2: read the callee before fixing words around a suspicious record value.** `minima.min_clearance` 0.0 on every
board looked like the cause; `rg -n clearance` on the callee (gridroute.py lines 59 to 62: max of the argument, the
board minimum and every netclass clearance) showed it is not, in 2 calls. The spec says so under "what the dry run saw".
**Why:** [[review-run3-ruling-and-missed-cause-expectation]]: my last cause expectation missed on a count coincidence.

**Rule 3: a frozen line's fix is not a reopen.** program.md Method direction 1 allows "fixes that the other lines
need"; decide the reopen question in one Next line + one History line: measure first, version only by a fixed word,
counted on the frozen line as the earlier fix version was.

**Rule 4: an eval/ release beside run series goes between a series' last run and its verdict step**, and the order
is written as a note on the series' bead (the Referee takes its in-progress task first, so priorities alone do not
order it): "verdict step only if eval/RELEASES has the g1 line, else do the release task's next step".

**Traps:** `cut -c1-N` cuts per LINE: `cat x.json | cut -c1-500` printed a 300-line JSON whole (about 6k tokens);
use `head -c N`. A `for d in ...; do ... $d` loop is refused ("Contains simple_expansion"): write a script.
`bd create ... --body-file` twice and `bd update -p` chain with && in one call. apply.py with --dry: asserts on the
ledger's line 25 ("retired).") and line 227 ("### fr-keepout") for History and note inserts (descending index order).
