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
- The release step's second half (REVIEW c20261011-111056: place-v1 read again under e7, 0 of 222 rows changed):
  runs/lead/review-111056/check.py recounts floor, bar and both line_gain readings from the stored rows files +
  `<stored id>-place-v1-sha/<name>/tiers-full.json` (a P0-fail row has no tiers-full and T2 = 0; a re-run pair counts
  with the mean of its two rows; rule texts are in the report's RULES section, read lines 19-62 once). A reading
  again with unchanged rows is NOT a second gain: counts stay, the best column gets "read under e7".
- Print the ledger row's columns before editing (led.py: split on " | ", lengths + starts): placement's best column
  still said "no line_gain verdict yet" two REVIEWs after the yes. And when a release is recorded, look in STATUS for
  sentences that say it is missing ("p1 has no hidden-test path" stayed in two lines after h1 was released).
- Builder's candidate table: recount its counts from table.tsv AND join it with my own PLAN file (intr.json) for the
  split; derive what the summary does not say (kept_B minus kept_A ref_p0 = the added boards' count; "not run" =
  the added boards, so no route of them exists). Item types of the added boards: Counter over summary.json, by
  script, before the sentence is written (my first draft dropped one type).
- Bash: `d=<path>; ... $d` is refused (simple_expansion): write the path out. `python3 -c "..."; rg ...` in one call
  is refused too: small files (peek.py, lines.py <numbers>, led.py) under runs/lead/review-111056/ print STATUS line
  prefixes, chosen full lines and ledger columns. REVIEW 094536 used about $2.3 of $4; REVIEW 111056 about $2.0 in
  17 calls.
- See [[review-registered-fix-version-and-bar]], [[review-noise-floor-step]], [[review-rescore-step-no-tier-read]].

## Index line as of 2026-10-11 11:55 (moved here whole to keep MEMORY.md small)
- [REVIEW of a bar from composed runs beside a two-sided pool reading](review_composed_bar_and_two_sided_reading.md) — recount from the sources (tiers-full.json, stored rows, fresh rows), not the composed folders: check.py in one call; say what the new floor is made of; "noisy" = T2 spread + clean flips; project file per side by wd/placed and wd/routed only; apply.py with find(prefix) for STATUS + ledger; cut Now's PLAN paragraph; second half (a suite read again, 0 rows changed): no second gain, print the ledger row's columns before editing (a stale best column), recount a candidate table against my own PLAN file; peek.py / lines.py / led.py
