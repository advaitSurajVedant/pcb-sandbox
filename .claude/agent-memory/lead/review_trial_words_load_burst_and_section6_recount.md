---
name: review-trial-words-load-burst-and-section6-recount
description: REVIEW of a builder routed trial with two fixed words (early reading, new setting against the search's pick) beside a Referee release line and a section 6 reading from stored rows; a load burst inside a wave that the per-wave reading missed; ledger count kept in two cells
metadata:
  type: feedback
---

A load rule that reads /proc/loadavg BEFORE each wave cannot see a burst inside the wave: at the REVIEW, put every
wave's window against the load file's samples, and at the PLAN write the rule on the samples inside the window.

**Why:** REVIEW c20261011-224350 (pcb-vhyw). The builder's 8 waves read 1.06 to 7.73 before their start (line 8), no
wave LOADED; runs/state/load.tsv read 46.44 at 23:12:34, inside wave 5 (start reading 3.25). The words held (both
sides of a board share a wave, r1 alone read the same direction), but the README did not carry it and a floor run
would have taken the burst into the floor.

**How to apply:**
- Wave windows in one snippet: per route folder the outer row.json (rc, wall_s, load1, loaded, wave); a wave's end =
  newest mtime of its row.json files, start = end - largest wall_s. Then `sed -n '/<date>T<hh>:<m>/,$p'
  runs/state/load.tsv | cut -f1-5`. Step bounds = the commit times (`git log -3 --format='%h %ci'`): they also say
  the Referee's step was not beside the builder's.
- Recount of an early-reading word: ut() over fr-work/freerouting.log (start line "Auto-routing stage started", pass
  lines "(U unrouted and V violations)", time stamp at the line start), class by both-below-both; the scorer row is
  wd/row.json (tiers.detail.unconnected_legal, tiers.T2_legal_completion, inner_router.commit, evaluator, scorer);
  input = sha256 of wd/placed.kicad_pcb against item0.json's I_sha / X_sha. check.py at runs/lead/review-224350/.
- A trial "new setting X against the search's pick I" on boards chosen because I had won says only whether X would
  change the returned placement THERE. Write that reach into the spec before the data (and name the untested class:
  boards where the pick did not win); the builder's note read it as a direction ("more margin hurts").
- The same placement routed again in the next step is a free spread measure: join I's routes over both steps (here
  at most 4 connections on one board, at most 2 on the other six) and name any class that rests on 1 connection.
- Section 6 recount from stored rows: per side the board mean over its runs, then the mean over boards, reproduces
  decide()'s means and clean shares; the same 12 lines read any other stored version's condition 4 (placement-v5:
  aquarius clean, WordClock not clean in run and re-run). Label it "my read, not a Referee result".
- A line's step count sits in TWO cells of its ledger row (the since-gain text and the builder-steps column): apply.py
  replaces both (the column stayed 8 at step 9; found one REVIEW later). Also the "N steps since it" phrase.
- apply.py by line index: assert each line's start, `--dry` first, insert Results and Next lines AFTER the edits
  above them and shift the indices below by hand (comment it). Cost of this REVIEW about $2.7: 14 calls before the
  apply, one check.py, one apply.py.
- See [[review-apply-step-and-confirm-word]], [[plan-block-before-bar-and-early-reading-dry-run]],
  [[plan-hidden-run-order-after-gate3]].
