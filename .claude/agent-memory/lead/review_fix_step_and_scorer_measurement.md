---
name: review-fix-step-and-scorer-measurement
description: REVIEW of a builder step that restores a registered default and adds a search table, beside a Referee measurement of a scorer defect - my own checks, the gain arithmetic to leave for the PLAN, the reach count, and cutting STATUS Now
metadata:
  type: feedback
---

When a step claims "the default reproduces the registered version again", I run the registered command myself on every
suite board and compare with the Referee's rows; when a Referee measurement names "N released rows", I count them with
one rg over every stored run.

**Why:** REVIEW c20261010-232946. The fix (pcb-bq5 item 0) held: 34 of 34 by my run, in under 2 minutes. The
Referee's pcb-t83 found 3 released rows with eval_net_mismatch where my PLAN's jq had named 1: my jq had read one run
(aa1), the flag sat in aa1, aa2 and aa3. A reach line in a spec that comes from one run is a guess about the others.

**How to apply:**
- Repro form: runs/lead/review-232946/repro.py (written with the Write tool; a heredoc with braces and quotes is
  refused). It globs every stored run of the version, builds the set of sha256.placed per board (a set of 1 on every
  board = the runs agree), runs the placer at HEAD with the registered flags, and also checks the test's data file
  against the rows. Then read the test: HEAD against the Referee's rows = two sides.
- Reach of a scorer flag over all stored rows, one call:
  `rg -c --no-ignore 'eval_net_mismatch": [1-9]' runs/eval -g 'results.jsonl' -g 'rows.jsonl'`. Do this at the PLAN
  that writes the measure bead, not after.
- Builder search table with a scorer column: (a) state 0's open count against the Referee's stored rows of the same
  placement, per board, over all stored runs (also shows which boards the registered version itself varies on);
  (b) sha256sum of OUT against the scored placed file; (c) search value against the scorer's T2/T3. Then write the
  gain arithmetic for the PLAN: sum of T2 differences / suite size against the floor (rule 1), new clean boards
  against rule 2's count, and say when a rule is "exactly at its mark" (no room for one board to fall back).
- A time rule in a search command: find the line where the fallback answer is written (place_search.py:159, before
  any routing), so a cut at the scorer's cap is known to leave a legal answer.
- A scorer defect found by measurement: Results gets one line (reach in inputs, in released rows, ceiling of the
  effect, what is not measured); Risks gets "FOR THE HUMAN (no decision asked yet)"; the release request is a Referee
  bead the PLAN orders; say which direction the defect counted in past verdicts (here: against the promoted version).
- STATUS Now had grown to 12 KB and is printed to every session (the lead was 61% of a day's list price): replace
  the previous REVIEW's paragraph instead of adding one, shorten paragraphs whose detail the ledger holds, and name
  the commit that has the old text. Assembly that worked: Write 3 part files, then head / sed -n 'Np' / cat with
  `>>` into one new file, wc -l, rg "^## ", cp. Related: [[review-ledger-surgery]].
- Bash forms refused or broken this session: `echo =====` (zsh reads = as a command lookup; use "-----"); a path
  with `{a,b}` ("Brace expansion"; use a glob). git status inside the sandbox lists character-device placeholders
  (.bashrc, .gitconfig, .claude/launch.json and the like): they are the sandbox's mount points, not files.

## Index line as of 2026-10-11 11:55 (moved here whole to keep MEMORY.md small)
- [REVIEW of a default-restoring fix, a search table and a scorer measurement](review_fix_step_and_scorer_measurement.md) — own repro run on every board (repro.py form); reach of a scorer flag by one rg over all runs (my jq had 1 row of 3); gain arithmetic left for the PLAN; scorer defect = Results line + "FOR THE HUMAN"; cut STATUS Now (12 KB, printed to every session)
