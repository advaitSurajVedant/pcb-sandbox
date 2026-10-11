---
name: review-composed-bar-and-two-sided-reading
description: REVIEW of a bar and floor published from composed runs (stored routes scored again + a few fresh routes) beside a builder's two-sided pool reading - the one-call recount from sources, what the floor then is, the project-file check, and the STATUS/ledger apply form
metadata:
  type: feedback
---

When the Referee publishes a bar from composed runs, recount it from the sources the composing read (the re-score's
tiers-full.json per pair, the stored rows, the fresh runs' results.jsonl), never from the composed run folders or the
Referee's tools; and write what the new floor is made of.

**Why:** REVIEW c20261011-094536 (e7 step 3, pcb-cead step 1). The composed folders are the Referee's output, so a
recount from them compares its work with itself. From the sources, one script settled every published number and gave
three facts no report line carried as such: the whole e6 -> e7 shift of the bar (+.000271) is one board's row; the 2
freshly routed boards have no spread, so the "e7 floor" is the e6 routing's spread read again (same SE, same noisy
list, the old load window still inside); and the "noisy" count (14) is boards with a T2 spread (13) plus one that
flips clean at equal T2, which is why my first count differed by 1.

**How to apply:**
- runs/lead/review-094536/check.py (uv run python): per run and suite, source row = fresh row on the named boards,
  else tiers-full.json; composed row equal on the compared keys and both sha256; run means, SE = sqrt(2 x sum of
  sample variances) / n, floor, clean per run, flips; rows that differ from the stored release's row; reference
  labels; champions.json hash of the bar files; the previous release's bar beside. Group membership (real /
  synthetic) from the bar file's boards. Label folder of a dev-v1 run = two parts (dev-part1of2, part2of2).
- Read only published rows: a pending version's rows (v22) and a suite not yet published (place-v1) stay unread.
- A test the Referee changed in the step: read its diff; "finds the old block under previous and still asserts
  its content" is a move, not a weakening.
- Builder's multi-side table: recount classes and the moved columns from each side's row.json; add how far the
  moved boards are from the band (8 of 16 under .05) and what the far-end baseline cannot show (a small step).
  Same design rules on every side: compare wd/placed.kicad_pro and wd/routed.kicad_pro per board; an rglob over
  the side's folder picks up fr-work intermediates and reads "differs" on half the boards.
- STATUS + ledger in one apply.py: find(prefix) with an assert on exactly one hit, guarded replaces that report
  when the anchor is missing, the ledger's best column by a unique anchor string, History line inserted before
  the newest one; all asserts before any write. Worked first run. A second small script cut the Now's PLAN
  paragraph (2.2 KB less in every session's start print): do that at each REVIEW.
- Bash: `d=<path>; ... $d` is refused (simple_expansion): write the path out. This REVIEW used about $2.3 of $4.
- See [[review-registered-fix-version-and-bar]], [[review-noise-floor-step]], [[review-rescore-step-no-tier-read]].
