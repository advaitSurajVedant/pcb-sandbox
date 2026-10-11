---
name: plan-suite-request-after-pool-reading
description: PLAN that orders a Referee suite request after a builder's pool reading; check first whether the pool class was selected by the best version's own output, and what a $4 PLAN can afford
metadata:
  type: feedback
---

Before ordering a Referee request for a suite built from boards a builder measurement selected, read HOW those
boards were selected. If the class comes from the current best version's own output (here: "CAN BE CLEAN" = no
counted DRC item on placement-v4's placed board), order a builder material step first: one table under that rule
AND an input-only rule, then the request bead depending on it (`bd dep add <request> <material>`), at P0 because
it waits on the human and both lines wait on it.

**Why:** two Nexts of mine said "ask the Referee for the request" without this look. One count of my own on stored
files (runs/lead/plan-111056/intr.py, one call) showed 6 of the 48 INPUT ITEMS pool boards have only items the
placement made and 14 of the 25 NOT PLACED are "no room": a suite from the 31 leans toward the placer it would
judge. A request written without that would have offered the human one biased rule.

**How to apply:**
- Stored files that answer it: runs/builder/pool-v2/table.tsv (class, placer, ref_p0), <board>/drc.json (KiCad
  items with texts "Pad 1 [net] of U1 on F.Cu", "Footprint R1"), runs/builder/pl/<board>/fixed.json (.fixed[].ref).
  Split: every part fixed, or one part and no board item = stays under any placement; else the placement made it.
  Label such a count "by item texts", and have the builder redo it by uuid.
- runs/builder/place_cands.json: .candidates is an array (board, author = repository URL, fp, layers, in_dev),
  .dropped is an object (a jq `.[0]` on it fails). data/manifests/ is the builder's; a "-candidates" manifest has a
  precedent (smoke-candidates-v0.json).
- `cut -f` on a tsv: print the header first; I read columns 3,4 when I wanted 2,3.
- Cost: this PLAN used about $2 of $4 in 20 calls; a call costs $.03 at the start and $.1 to $.2 later. Read
  program.md lines 3-18 and 41-175 once with cut -c1-420; write bead bodies, now.txt, next.txt and apply.py as
  files, one apply call. bd create prints the id; the dep is a second call (no shell variables).
- git status inside the command sandbox lists untracked root dotfiles (.bashrc, .gitconfig, .claude/commands):
  not mine; say so in the handoff once, do not chase.

**The PLAN after it (c20261011-114252: request bead ready, builder idle, a pending version with a deferred scoring bead):**
- Read the request spec for cells it will have to write as "not run" (here rule B's 6 extra boards: no grid packing,
  no route). Order the builder a [measure] that fills exactly those with the EARLIER measure's tool and readings
  (scripts/pool_v2_route.py: run_one takes any board name, its lists and tables read boards.txt of the 31), output in
  a new folder, old folders' bytes guarded by a test, "decides nothing, not added to the earlier counts" fixed in the
  spec. No dependency: a note on the request bead says "use the table if it exists, do not wait" (the builder runs
  before the Referee in a cycle, so it normally exists).
- Referee order = request (set in progress: `bd ready --claim` does not follow priority), then the pending version's
  launch, then the no-routing verdict beside that job, then the verdict. On the no-routing verdict bead: a note that
  a fall re-run waits for the live job's exit code. Rewrite a deferred scoring bead with --body-file (notes stay):
  paths of bar, floor and composed rows from the Referee's last handoff, checked with one ls.
- No ledger edit when no version was scored: say so in the handoff. Hidden-test call waits for the pending verdict
  (the line's best is not known before it).
- Forms: `echo ======` kills the rest of a zsh command ("= not found"): use `echo ---`. A 16 KB bead: bd show into
  a runs/lead file, then sed -n slices. Every bd write prints a sandbox violation for eventsapi.dolthub.com
  (dolt telemetry): the write still goes through. This PLAN: $2.0 in 16 calls.

Related: [[plan-publish-step-and-two-sided-pool-measure]], [[wait-plan-builder-measure]], [[plan-at-job-exit]].

## Index line as of 2026-10-11 11:55 (moved here whole to keep MEMORY.md small)
- [PLAN of a suite request after a builder's pool reading](plan_suite_request_after_pool_reading.md) — read how the pool class was selected (the best version's own output = a leaning rule): intr.py splits stored drc.json items by fixed.json refs in one call; builder material bead with an input-only rule beside it, request bead P0 with bd dep add; a PLAN costs about $2 in 20 calls; the PLAN after it: builder [measure] on the cells the request would call "not run" (no dependency, "use if it exists"), request in progress, then the pending version's launch before the no-routing verdict; `echo ======` breaks zsh
