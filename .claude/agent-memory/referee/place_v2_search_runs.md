---
name: place-v2-search-runs
description: pcb-n4o3 (joint-search-v2 on place-v2 under e7) — step 0 done 2026-10-12: the main-tree ruling for a search candidate and its named check, the tools for runs 1 to 3, the minutes a run takes, and the traps found while writing them
metadata:
  type: project
---

pcb-n4o3 scores joint-search-v2 (4caa5f9, registered at e1d8e17, version 2) on place-v2 under e7 / p1: step 0 (no
routing) DONE 2026-10-12, then runs 1, 2, 3 one per step, then the verdict (after release g1 is recorded, pcb-sy38).
Follows [[place-v2-version-runs]] and [[h2-record-tree-rule]]; the place-v1 run of the same search is in
[[place-v1-p1-run]]. Handoff comms/handoffs/referee/2026-10-12-pcb-n4o3-step0.md; note on the bead
(runs/referee/joint-search-v2-place-v2/step0-note.md).

**Ruling (mine, three points "for the lead to overrule": read the next PLAN or REVIEW before wave 1):** the runs count
from the MAIN tree with a named check, not from a worktree. The check: (a) every wave's pre and post: tree rule ok, the
search's archive (eval.e2e.tree(4caa5f9): router/, eval/, tools/, pyproject.toml, uv.lock = 127 files) blob for blob,
router/fr_keepout at 4caa5f9 = f5d8428's, the pin's archive, the registration; (b) once per run (`rec.py check`): a
probe from the archive resolves every module under it; (c) after each run, before any score: on every board where the
search returned state 0 ("v4-spread2") sha256(placed) = placement-v4's run 1; the scored board = the search's out_sha.
**Why:** a place_suite run executes none of the main tree's router/ (no eval/ module imports it; the search starts its
placer, its own router copy and its value with cwd = its own archive: place_search.py ROOT). A worktree at the lead's
commit would hold a router/ that is not 4caa5f9's either and would start the same archives.
**How to apply:** for any candidate that starts sub-processes, read its source at its commit for every cwd and import
before ruling, then witness it with a probe (find_spec origins from the tree) instead of arguing from memory.

**Tools:** runs/referee/joint-search-v2-place-v2/ rec.py (check, pre, post, waves; loads pcb-jy5i's recorder),
wait.py RUN WAVE (for a background wave; load records only), step0.py, dry.py;
scoreboard/tools/place_v2_search_run.py N [--check] (loads place_v2_version_run.py UNCHANGED, passes cfg=, adds the
search block and 3 checks; a run step adds its line to CFG["runs"]); tests scoreboard/tests/test_place_v2_search_run.py.

**Minutes:** a run is about 85 to 95 min, not 42: 8 waves (1, 4, 5, 6, 7, 9, 10, 11) hold a board that routes 242 to
266 s under placement-v4, and the search adds up to 275 s before the suite's router runs again (place-v1: 263 + 227 s
= 8.2 min). Those 8 waves go as background calls (timeout 900000) + wait.py; suite order and waves of 3 are kept (same
plan as the bar's and placement-v4's runs). A 25 s background call reported back in the session; a 9-minute one was
not tested (wave 1 of run 1 is the test).

Lessons:
- `git hash-object --stdin-paths` run inside an archive tree under the repo reads the paths from the repository's
  top level: it compared the MAIN tree's files and named exactly the files that differ between the commit and HEAD.
  Hash in Python (sha1 of "blob <len>\0" + bytes) or pass absolute paths as arguments (the grid recorder's way).
  A check that names exactly the HEAD-diff files is a check that read HEAD.
- A new candidate kind = a NEW wrapper tool that loads the published one and passes cfg=, never an edit of the
  published tool (`build(cfg=CFG)` binds its default at definition, so setting module.CFG is not enough).
- The search's log record has a "value" key (its own view of its result): a tool that runs before the rules are
  hashed reads "returned", the trial count, "seconds" and "out_sha" only; a test holds a sentinel value out.
- The Read tool cannot read $TMPDIR: put a source copy for reading under runs/referee/<bead>/ (as .txt).
- A compound call `uv run python .../rec.py check RUN; jq ...` was refused while the check alone ran; `$?` is refused.
- Step 0 cost about 30 calls and 3.2 dollars with recorder, tool, 11 tests, note and handoff.
