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

Related: [[plan-publish-step-and-two-sided-pool-measure]], [[wait-plan-builder-measure]].
