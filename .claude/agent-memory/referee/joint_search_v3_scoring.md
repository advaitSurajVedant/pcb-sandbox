---
name: joint-search-v3-scoring
description: pcb-3gda (joint-search-v3 on place-v2 against joint-search-v2) - item 0 ruling of 2026-10-13 = NO composed rows, 3 full runs; why a search version's stored rows cannot stand by a placed-board check; run 1's first half done 13:52 (waves 1 to 6, no score read), the recorder copy and the stops a copied recorder inherits, the verdict tool's dry run, what the second half must do first
metadata:
  type: project
---

pcb-3gda scores joint-search-v3 (e609f38 = joint-search-v2's command + --copper-contact on every state's placer
command) against the line's best joint-search-v2 (4caa5f9) on place-v2 under e7, place-v1 guards. The bead stays
in progress. Item 0, the RULING, is done (2026-10-13, about 10:40): runs/referee/pcb-3gda/ruling.md and a bead note
that starts RULING. It waits for the lead's word at the REVIEW (points a, b, c of the ruling) before item 1.

The ruling: NO joint-search-v2 row stands as joint-search-v3's; 3 full runs on place-v2 (run ids
joint-search-v3-place-v2-e7-r1, -r2, -r3, the way of [[place-v2-search-runs]]); the place-v1 guard is not carried
either (one full run + one re-run by the rule of joint-search-v2's place-v1 reading, from a worktree at fdd5eef,
after the place-v2 runs).

**RUN 1, FIRST HALF DONE 2026-10-13 13:52** (waves 1 to 6, 18 boards, no score read, no tool edit; about 50 calls,
2.6 dollars): recorder folder runs/referee/joint-search-v3-place-v2/ (rec.py = a copy of pcb-n4o3's with C = REG =
e609f38, the command + --copper-contact, version 3; wait.py, half.py, loadwit.py). Minutes 8.15, 4.37, 5.18, 8.97,
8.88, 7.17; no hold, no LOADED wave; witness 1448 files, 90 counted, rows prefix sha ed2abd00. NEXT = the second
half by the handoff 2026-10-13-pcb-3gda-run1-half1.md (it holds the wave lists, the launch command and the wrapper
plan). Three rulings on the bead under RECORDER RULING wait for the lead's word.
- A copied recorder inherits stops that were FACTS of the earlier candidate: v2's "the search's router/fr_keepout =
  the pin's" cannot hold at e609f38 (5 files of v22/v23 code). Before the first `check`, run each stop's git command
  by hand for the new commit; replace a stop that cannot hold by "differs in exactly the known files" and say so on
  the bead before wave 1. Same for the report tool's closing checks (state-0 boards = placement-v4's run 1 cannot
  hold when the switch changes state 0): rule it before any row, build the wrapper on made-up records.
- The verdict tool's dry run = a pytest file under runs/referee/<bead>/ that imports the helpers of
  scoreboard/tests/test_gain_place_suite_e7.py (flat, go with mode="comparison"); 2 calls. It showed a fact worth
  saying before the data: a removed short alone holds NO gain rule (rules 1, 2, 3 know mean T2, clean, up by .10).
- A lead's "load under 2, read twice 3 minutes apart": sleep is refused, so loadwit.py HH:MM:SS waits in Python and
  prints time, load and the age of a folder's newest file. Do the no-CPU writing (ruling note, step.json) in the gap
  and run the probe (`rec.py check`) only after the second reading.
- Side tasks "beside a wave" (pcb-3oa2, pcb-r7bm step 2) were not started: a wave leaves clock time, not dollars
  (each call re-reads the context). Say so in the note instead of starting a ruling in the gaps.

**Why:** a search picks its returned board inside the candidate's OWN tree (router/search/place_search.py: ROOT =
the file's tree; each state is routed with `python -m router.fr_keepout` run there and valued by
router.search.loop.value; one clock for placer, routes and trial_fits). So "unchanged" needs three things: U1 every
state's placed board byte-identical (all four states), U2 all other code the search runs identical in both trees,
U3 the same time path. U2 failed at blob level for every board: `git diff --stat 4caa5f9 e609f38 -- router` = 13
files, +673 -42 (5 files of router/fr_keepout from v22 and v23, loop.py with 82 lines added at value(), and the
tree's eval copy differs in geom.py and metrics.py, e7's pad model). In [[placement-v6-composed-ruling]] no option of
a placement version reaches the router, so placed bytes were enough; for a search they are not.

**How to apply:**
- Before ruling on carried rows for ANY version: one call, `git diff --stat <line's best commit> <new commit> --
  router eval`. A version whose candidate tree routes or values on its own (search) needs tree identity, not only
  placed-board identity. A version registered days after the line's best is never "the best + one switch".
- First runs step (after the lead's word): try on made-up records whether the frozen gain_place_suite_e7.py writes a
  line_gain word against another version's 3 runs (in pcb-n4o3 that side was comparison_gain, the line_gain side
  was the bar); if not: a bead note and the lead's word, no tool edit. Recorder = a copy of pcb-n4o3's with the new
  run ids; the place-v2 tree rule is the first call of each run step.
- The report needs: line_gain by rules 1, 2, 3 with pcb-c1ii's GUARD RULING; the put-up rule's (a), (b), (c) from a
  separate composer built on made-up records before run 3 ends; one informational column (per board, whether each
  state's placed-board sha256 in the v3 search logs equals v2's stored one; not yet seen that the suite keeps the
  search log: look at one stored board folder first, the folder is not runs/eval/<run>/<board>).
- NOT CHECKED in the ruling step, say so if it comes up: whether loop.value reads eval/geom.py or metrics.py; the
  diffs under router/fr_keepout; search/__main__.py's 20 lines.
- After a session cut off by a usage limit with no partial work: finding the step again cost 9 calls. Cheapest path:
  `bd list -s in_progress ... | jq` for ids and titles, `bd show <id> --json | jq -r '.[0] | .description, .notes'`,
  Read STATUS.md from the "## Next" line (rg -n "^## " first). A lead's "at most 15 calls" cannot hold then: the
  step took 29 calls; say the count in the handoff.
- bd: `bd update <id> --append-notes "<text>"` appends (plain --notes REPLACES every note).
