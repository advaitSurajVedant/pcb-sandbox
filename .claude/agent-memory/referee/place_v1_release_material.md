---
name: place-v1-release-material
description: place-v1 release material (2026-10-10, pcb-6wn step 2) - how to rebuild and check the suite file and the frozen copy, what input_t3 does and does not show, traps when the e2e pin moves, and two call-budget savers
metadata:
  type: project
---

The place-v1 suite file (eval/suites/place-v1.json, 34 kept, sha256 90f48f35...b678 at step 2) and the frozen copy
of the input conversion (eval/place_v1_make_input.py) are generated, never edited by hand:
`tools/q python3 runs/referee/pin.py uv run python -m eval.make_place_v1 [--check]` (1 s; needs
runs/eval/place-v1-reference-v21-e6). eval/place_suite.py reads the suite file by default and refuses a board file
whose sha256 differs. See [[place-e2e-scorer]], [[grid-first-fit]].

**Why:** the release request (pcb-6wn step 3) quotes the suite sha256; any rebuild that changes it (a new reference
run, a manifest edit by the builder) must be named there, and old runs keyed to the builder's manifest need new ids.

**How to apply:**
- input_t3 comes from p0_drc.json, which has the board's OWN severities (only courtyards_overlap forced to error);
  T3 uses metrics.POLICY. Before a T3 claim from a P0 report, compare per kind with the row's
  tiers.detail.error_types (place-v1: equal on all 35 but cat-trainer, track_dangling 1 from routing).
- "Can never be clean" needs the parts split, not the count: one_part 217, fixed_parts 17, with_free 0 on place-v1.
  An item between two parts with a free one would vanish under another placement.
- Moving the e2e pin breaks test_e2e's tree test in two quiet places: eval/VERSION at the eval commit (cce1b7c says
  e6) and the "newer router/ is not in the tree" marker (router/place exists at f5d8428; router/search does not).
- The stored reference through the conversion gives the stored input, fixed.json and reference byte for byte
  (3 boards): a resave by pcbnew 9.0.8 of its own file is stable, so a hash test against SHA256SUMS works.
- Release request (step 3): comms/rfc/2026-10-10-place-v1-release.md, open; six lettered options. Check its status
  line before any release work: the name (option 6) decides which files I edit.
- A release name is not free: metrics.EVALUATOR is a constant in eval/metrics.py (on the dev scoring path) and
  eval/PROTOCOL.md section 1 forbids comparing rows of two evaluator names (publish.py status, aa_runs.py and
  bar_pairing.py check it). When a release leaves the scoring path byte-equal, say so with the diff AND say what a
  new name does to stored rows: propose a separate scorer name (p1) or an explicit "rows count" sentence.
- "Is file X on the path that scores a routed dev board": `uv run python
  runs/referee/place_v1_release/import_closure.py` (ast over eval/ and scoreboard/, 90 modules, lazy imports too;
  edit DRAFT_BEFORE and dev_entries). Pair it with `git diff --name-only <release> HEAD -- eval/`: the diff also
  covers modules started as subprocesses, which the import graph does not.
- Call budget: many exact edits = one script with count-must-be-1 replacements
  (runs/referee/place_v1_release/apply_edits.py), then one run; `bd note <id> --file <txt>` takes any punctuation.
