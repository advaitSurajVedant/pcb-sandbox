---
name: joint-search-v3-scoring
description: pcb-3gda (joint-search-v3 on place-v2 against joint-search-v2) - item 0 ruling of 2026-10-13 = NO composed rows, 3 full runs; why a search version's stored rows cannot stand by a placed-board check, and what the runs and verdict steps must do first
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
