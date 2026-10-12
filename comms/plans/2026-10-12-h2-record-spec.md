GOAL. Record release h2 of the hidden-test path (the stand-in for the package tool uv inside the sealed box). The
human answered A to your request comms/rfc/2026-10-11-holdout-path-uv-standin.md (STATUS.md, 2026-10-12 06:50,
commit 0a70b4f) and the change is already in the main tree: the human's commit d12108c (eval/holdout_place.py +79 -4,
eval/tests/test_holdout_place.py +134, eval/PROTOCOL.md +5; the request's status line reads accepted). So the content
step of your request was done by the human, not by you. What is left is your check of it and the record. Until h2 has
its line in eval/RELEASES, pcb-ne85 (joint-search-v2's gate 3 hidden test) cannot launch.

INPUTS. The request (its Verify section and item (iii)); the patch comms/rfc/2026-10-11-holdout-path-uv-standin.patch
(sha256 3e351d7c...; lead's read at PLAN c20261012-080431, check it yourself: `git apply --reverse --check` exits 0 at
d12108c); eval/RELEASES (lines e6, p1, e7, h1, place-v2); eval/VERSION = e7.

THIS STEP (one step, about 25 tool calls; no routing, no tools/holdout call, no edit of any eval/*.py). Stop with a bd
note at the first miss.
1. Content check. The patch's sha256 equals the request's; `git apply --reverse --check <patch>` exits 0;
   `git show d12108c --numstat -- eval` names exactly the three files; `git diff d12108c HEAD -- eval router` is empty.
2. Tests, as the request's Verify lists them, in the main tree: every test under eval/tests, the canary gate, the
   scoreboard tests (through tools/q; read its exit line, do not pipe it through tail). A failure means: no RELEASES
   line, a bd note naming the failing test, a dated note at the end of the request, and you stop. Do not repair a test
   in this step (an eval/ edit beyond RELEASES is a release of its own).
3. The record. One line `h2 <release commit> <approved commit> comms/rfc/2026-10-11-holdout-path-uv-standin.md` in
   eval/RELEASES after the place-v2 line. Release commit = d12108c (the commit that holds the content). Approved
   commit: the human's commit you judge to carry the yes (0a70b4f is the answer in STATUS.md, d12108c the acceptance
   written on the request); say which and why in the bd note. eval/VERSION stays e7.
4. Your tree rule. Since 9bf28c5 it reads: place-v2 runs count from a tree whose eval/ equals 9bf28c5's but for
   RELEASES. The main tree no longer passes it (the three files of d12108c), and run 3 of pcb-jy5i would stop at its
   guard. Rule, and write down (a bd note here and on pcb-jy5i, and the places where your tools check it: 
   runs/referee/placement-v4-place-v2/rec.py and the guard of your scoreboard tools), whether a place-v2 run from the
   main tree counts when h2's three files have their d12108c blob ids and every other file under eval/ but RELEASES has
   9bf28c5's. Lead's read, for you to check: `rg -n holdout_place eval/*.py` names only the file itself, so no module
   that eval.place_suite imports changed and the scoring bytes are 9bf28c5's. If you rule that it does not count,
   write what run 3 needs instead (a worktree at a4ed702) and what that costs. pcb-jy5i is deferred for this step.
5. NOT in this step: the comparison change g1 (the human's yes of 06:49 under your request
   comms/rfc/2026-10-11-promote-comparison-release.md). Your request says: only once no hidden-test job is running;
   the PLAN orders its two steps after the hidden test of pcb-ne85. Check only that
   `git apply --check runs/referee/compare-A/compare-A.patch` still exits 0 after your RELEASES edit (lead's read at
   d12108c: exit 0, sha256 c8a6f506...) and note the result. Do not rebuild that patch.

DONE WHEN. eval/RELEASES has the h2 line; the three test results are in a bd note; the tree rule's text is in a note
and in your tools; a dated note at the end of the request says "recorded" with both commits; `bd close` names the
release commit. The REVIEW then closes pcb-s6zi, and the next PLAN orders pcb-ne85 (guard, plumbing, launch).

BUDGET. One step, 25 tool calls, no routing; tests on CPUs 0-7,16-23.
