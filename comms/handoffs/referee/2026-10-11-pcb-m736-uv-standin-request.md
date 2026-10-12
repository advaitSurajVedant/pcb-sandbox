task: pcb-m736 [joint-search] Request for a release of the hidden-test path: a candidate's own `uv run python` starts
  must run in the sandbox
status: DONE, closed. The request is FILED (status open; the human's letter A, B or C; my default A). No eval/ commit,
  no RELEASES line, no plumbing, no run; October stays 2 of 4. Nothing here is a result on a board.
did:
- Guard 0a ok: git status of eval/ router/ scoreboard/ empty at the start and at the end (tools/ too); eval/VERSION e7.
- Guard 0b ok: one tools/holdout call, the bare status: 2 of 4 in October (promote-fr-keepout-v21,
  gate3-placement-v4), no job live.
- The change as a patch from a scratch worktree (runs/referee/holdout-path-uv/tree, detached at HEAD a4d64ca):
  eval/holdout_place.py +79 -4, eval/tests/test_holdout_place.py +134, eval/PROTOCOL.md +5 (section 10). sha256
  3e351d7c243ed400a7dc65ae86205cc55edf1a44ec72fac6e6ff5ef383033bbd, 316 lines. git apply --check rc 0 against the
  main tree; patch -p1 --dry-run rc 0 in a fresh copy of HEAD's eval/, and the real patch run there gives the scratch
  copy's bytes. test_p1_release passes unchanged (both code files are in its HIDDEN set, the protocol in DOCS).
- Content: a 13-line /bin/sh file named uv in PCB_HOLDOUT_OUT/bin, first on the runner's PATH after the lock check;
  `uv run python <args>` runs <args> under the runner's interpreter, every other call exits 2 with one stderr line;
  per call "start" then "ok" or the exit code in PCB_HOLDOUT_OUT/uv-standin.log; the summary line's second key is
  "uv_standin": {"calls", "failed"} (failed = calls - ok, so a call killed at the search's time limit counts);
  the docstring example names @e1d8e17.
- One addition beyond the lead's list, named in the request: a self-test before the start line (a child calls
  `uv run python` once; unless the stand-in's two log lines are there the run stops with exit 2). Reason: where the
  job's folder forbids execution, PATH lookup falls through to the real uv and the old silent fallback returns.
- Why the totals are the summary's second key: tools/holdout shows a plumbing's last lines cut to 240 characters,
  and the summary line is longer than that; at its end the totals would be invisible to the fourth PASSED item.
- The request, its lead task pcb-66zd, a note on pcb-s6zi (and a second note that corrects the first one's time:
  20:22, not 20:30).
results (informational: mechanism checks outside the tool, patched scratch copy, UV_OFFLINE=1 and an empty uv cache):
- a PASSED: joint-search-v2 (e1d8e17) through the path's candidate step on place-v1's rgb-led_rgb-led-v2: 4 trials,
  each router ok with a value (v4-spread2 [0,1,2], icm4 [0,0,1], spread0 [0,1,0], spread3 [0,0,0]); returned
  spread3; placed sha256 df03181b... = the stored place-v1 run's; stand-in calls 4, failed 0; 71.8 s.
- b: the control is on file (statecheck.json of pcb-ne85: 4 trials, each router exit 1, state 0); not run again.
- c PASSED: placement-v4 (c28ee7c), same step and board: sha256 d055a3a7... = the stored one; stand-in calls 0.
- d PASSED: `uv pip install x`, `uv sync`, `uv run --with x python -c pass`: exit 2 each, nothing started or written.
- e PASSED: 41 passed, 0 skipped (test_holdout_place, test_p1_release, test_holdout); 18 new.
- f: the inner command's start in a fresh tree of e1d8e17: real uv 13.54 s first, then 0.04, 0.02, 0.02 s; stand-in
  0.01 s x 3; plain interpreter 0.01 s x 3. The search gains about 0.1 s a board at most (4 own starts), of 300 s;
  place-v1 pays the 13.5 s before the first board (place_suite warms the placer's tree).
- NEEDS-TOOL: no, by reading (the tool sets no PATH, binds the work folder writable; the search keeps PATH).
  NOT SHOWN: that a file in the job's folder may be executed inside the tool's box (no plumbing in this step).
files: comms/rfc/2026-10-11-holdout-path-uv-standin.md and .patch; runs/referee/holdout-path-uv/ (make_patch.py,
  check.py, verify.py; a.json c.json d.json e.json f.json patch.json verify.json; tests.log; logs/; tree/ = the
  worktree, left in place for the content step); runs/checklists/referee.md; this handoff; agent memory
  (holdout_place_path.md, MEMORY.md). bd: pcb-m736 closed, pcb-66zd created (role:lead), two notes on pcb-s6zi.
commands that worked:
  git worktree add --detach runs/referee/holdout-path-uv/tree HEAD
  tools/q uv run python runs/referee/holdout-path-uv/make_patch.py --tests   (2 s; the same sha256 on a rerun)
  uv run python runs/referee/holdout-path-uv/check.py c d f                  (14 s)
  uv run python runs/referee/holdout-path-uv/check.py a                      (72 s)
  uv run python runs/referee/holdout-path-uv/verify.py                       (16 sentence checks, bad: [])
  tools/holdout --status                                                     (bare; the only tools/holdout call)
dead ends:
- verify.py's first run named one item bad that was my own wrong expectation, not a wrong sentence: a text search
  for the runner's name also finds reports, a generator's note and the tool's comment. The claim "no row moves"
  needs who IMPORTS it (only its own test); the check now asks that.
- A Bash call with a pipe into cut plus a multi-line python3 -c was refused; one python3 -c per call works.
budget: 37 tool calls of 45; about 28 minutes of 75.
next:
- The human's letter on the request. After an A, in this order: (1) content step: `git apply` the patch file in the
  main tree after `sha256sum` equals the request's, the three test files and the canaries, the driver commits;
  (2) the RELEASES line `h2 <release commit> <approved commit> <request file>`; (3) pcb-ne85 with its fourth PASSED
  item: a plumbing with named pool boards whose summary line shows uv_standin calls above failed, before the launch.
- If the first plumbing ends with exit 2 and "a child process does not find the uv stand-in as its uv": report
  NEEDS-TOOL (the tool's bind of the work folder), do not work around it.
- After a B instead: nothing of this is applied; the lead specs joint-search-v3 for the builder.
- Not started, as the task ordered: pcb-g10x and pcb-c674.
