---
name: pin40-move
description: pcb-d90n placement pin move to router v40 — step 1 done 10-22 (pin file, RELEASES pin40, step-3 scripts frozen); step 2 gated on the e12 bump being recorded
metadata:
  type: project
---
Step 1 (cycle 20261022-185927-c1): runs/referee/pcb-d90n/pin_v40.json (sha bbc17d68; da9944fc, eval 88a24b80, 300 s,
seed 0, pin37 cmd + --power-pour-after --retry-left). RELEASES `pin40 b893c4f6 b893c4f6` (commit that wrote v40 into
champions.json). read_pin40.py --job JOB and write_champion_place_pin40.py written + frozen, NOT run.

**Why the gate:** while e12 is STAGED in the main tree (metrics.EVALUATOR "e12", VERSION e11), a place run from
eval/jobs/place_release.py scores from the job's commit (no release worktree, unlike aa_runs.py), so its rows say e12
from a tree that is neither e11 content nor a recorded e12: it counts under neither.
10-23 11:58: the lead's no-bump path (give eval/jobs/place_release.py a release worktree) STOPPED by its own clause:
that file is blob-pinned (test_p1_release E9_READER_FILES, "stays as committed") and in e11's content (only
eval/RELEASES exempt), so any eval/ edit or new file breaks only_e12_stage = an evaluator-tree change, RFC territory.
**How to apply:** before ANY place-suite launch, check metrics.EVALUATOR == eval/VERSION and the tree rule of that
evaluator exists. Step 2 run id = joint-search-v5-place-v2-rs2-e12-pin40-r1 after the e12 record (see
[[tidy-numbers-step1]] AFTER BUMP). Step 3 also edits test_pin_v37's place-v2-rs2 entry test. Related: [[pin37-move]].
