---
name: e7-release-step2
description: How step 2 of the e7 release went (pcb-bmpf, 2026-10-11): launch before the RELEASES edit, the fresh 2-board runs, the pairs files for scoring stored boards again, and what the rescore tools cannot do
metadata:
  type: project
---

e7 is a recorded release since pcb-bmpf: eval/RELEASES lines e7 and h1 both name fdd5eef (approvals 7195ef5 and
f57859a). Step 3 (scoring stored boards again, bars, v22's verdict) reads runs/referee/e7-rescore/PLAN.md.

**Why:** tools/gpu-run refuses to start while eval/ or router/ has an uncommitted change, so in a release step the
routing job is launched first and eval/RELEASES is edited after it. publish.py labels a run by its eval/ bytes
against the release commit, not by when the line was written.

**How to apply:**
- Launch tool to copy: runs/referee/e7-fresh/make_plan.py (`plan`, then `one <v21|v22> <board>`: it adds and removes
  its own worktree in-session, 108 s on prog-cc with the canary gate). 44 calls for the whole step; launch at call 20.
- eval/jobs/aa_runs.py and eval/run_suite.py run ONE board at a time and have no switch for more. A spec that asks
  for "3 at a time" cannot be met without an eval/ edit: say so, keep one at a time (the e6 runs' load: aa1 wall
  4996 s against 4744 s of board runtimes). A canary gate costs about 85 s per run_suite call under e7.
- runs/referee/e7-rescore/build_pairs.py builds one pairs file per tiers_rescore call (at most 80 pairs: the tool
  stops starting pairs 550 s after its start, 4 at a time) and copies the bead's rule into PLAN.md by code
  (`bd show <id> --json`, text between two markers). 826 pairs in 19 calls: dev-v2 56 per run, dev-v1 97 per run,
  place-v1 34 per run (26 for grid: 8 no-fit rows have no boards). Stored rows hold no scoring time to balance by.
- tiers_rescore.py keeps tiers-full.json per pair, never KiCad's DRC JSON. e0_backfill.py keeps the JSON but is
  fixed to e5 (constant RELEASE, RUNS list): for e6 or e7 it needs a twin and a tree at the release commit. See
  [[e0-backfill]].
- Step 2b DONE (pcb-iy84, 2026-10-11): 834 of 834 pairs scored under e7 in 8 minutes of wall, not 69: dev-v2 1.22 s
  per pair, place-v1 0.47, dev-v1 0.24 (4 at a time). Plan a rescore at 1.5 s per pair, not 20. Rows by
  runs/referee/e7-rescore/rows_map.json and DONE.md; run_call.py (one call + checks + done.tsv line; chain with &&),
  close_check.py (closing check that can fail).
- PLACE-V1 PAIRS NEED stored_sha256: build_pairs.py's place_pairs() wrote none, so tiers_rescore's input_is_row and
  routed_is_row failed on every row. The row's hashes are rows.jsonl sha256.placed (= the pair's input) and
  sha256.routed: sha_place.py `fix placed routed` writes pairs/<label>-sha.json; the place-v1 e7 rows live in
  out/<label>-sha, and out/grid-place-v1-p1-aa1-place-v1 is the failed call (not rows).
- tiers_rescore.py PRINTS counts of rows that differ from the stored ones (and summary.md holds them): when a
  bead says "no tier read", run it through a wrapper that keeps stdout in a file and checks only exit, evaluator,
  cap, sha_ok. A check that fails by construction (a missing witness) is a defect of the plan file: stop, find the
  witness the row records, score again into a new folder, keep the old one, name it.
- pytest through tools/q with -q prints dots only here (pyproject already passes -q): count the dots, or leave -q
  out to get the "N passed" line.
- A one-board check leaves a run folder (fr-keepout@v21-e7-one) that is not a numbered run: name it in the handoff
  so nobody takes its row into a bar. See [[fix-version-launch]], [[scorer-pad-offset-error]].
