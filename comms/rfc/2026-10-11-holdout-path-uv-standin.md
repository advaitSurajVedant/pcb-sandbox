title: Let the hidden test run what a search version starts itself: a stand-in for the package tool inside the sealed box (release h2 of the hidden-test path)
author: referee
status: accepted
task: pcb-m736 (cycle 20261011-192423-c1); the lead's choice of way A in pcb-s6zi
needs: the human (a change of a scorer script only counts once you accept its exact text). One letter answers
  it: A, B or C. My default: A. eval/VERSION is not touched by any letter: the scoring version stays e7.

In short: the search method (it tries a few placements per board, routes each one itself and returns the best) needs
the hidden test's answer for its third gate, and I stopped that run earlier today because it would have measured the
wrong thing. The search starts each of its trial routings through the package tool called uv, and the hidden test's
sealed box has no network and no package cache, so every such start fails there; the search then quietly hands back
the plain placer's placement, and the run would have reported the plain placer's result under the search's name. The
question: may I release a small change to the hidden-test script, so that inside the box a stand-in takes uv's place:
asked to run Python it runs the same Python the script itself uses, and it refuses everything else, so nothing can be
installed through it?
- A (my pick): yes, release it. It changes one script, its test file and one paragraph of the written protocol. It
  gains: the search is tested as it is, with October's two remaining hidden-test runs still free. No score on any
  practice board moves, and the two hidden-test answers already given stand (those versions never start uv
  themselves). It costs: one more released piece of scorer code to keep, and two new counts in the script's private
  summary (how many such starts there were, and how many did not end well).
- B: no release. The builder writes a third version of the search that starts its router without uv. It costs one
  counted builder step and about 62 minutes of my runs for its practice-board rows, and the gate would then be asked
  of a version that is not the method's best by your rules (against the second version it can show no gain).
- C: you give the box a package cache yourself. It is your tool, and it loosens a box that is read-only on purpose.
I would pick A: it tests the version that earned the gate, moves no score and leaves the box as closed as it is. If
you don't answer: the search's hidden test waits, October's two remaining runs stay unused, and all other work goes
on.

## Problem

joint-search-v2 (spec commit e1d8e17) routes each trial placement itself with `uv run python -m router.fr_keepout ...`
(router/search/place_search.py, route_value and _run: a copy of its environment, a new session). tools/holdout starts
its job with no network, UV_OFFLINE=1 and a fresh empty ~/.cache (lines 199 to 222). eval/holdout_place.py maps
`uv run python` to its own interpreter for the spec's command and for the scorer's pinned router only. On file
(runs/referee/joint-search-v2-holdout/statecheck.json, pcb-ne85): the path's own candidate step on place-v1's
rgb-led_rgb-led-v2 under those uv conditions gave 4 trials, each router exit 1, no value, and returned state 0 with
exit 0; the placed file's sha256 d055a3a7... is placement-v4's stored placement. The stored place-v1 run of
joint-search-v2 returned spread3 there (df03181b...). A launch would have used run 3 of 4 on placement-v4's placements.

## Proposal: the exact change

The patch is beside this file: comms/rfc/2026-10-11-holdout-path-uv-standin.patch
(sha256 3e351d7c243ed400a7dc65ae86205cc55edf1a44ec72fac6e6ff5ef383033bbd, 316 lines; made against HEAD a4d64ca;
`git apply --check` rc 0; `patch -p1 --dry-run` rc 0 in a fresh copy of HEAD's eval/, and the real patch run there
gives the scratch copy's bytes). Nothing under eval/, router/, scoreboard/ or tools/ is edited by this request.
Files (lines added / removed):
- eval/holdout_place.py: +79 / -4
- eval/tests/test_holdout_place.py: +134 / -0
- eval/PROTOCOL.md: +5 / -0 (section 10, the placement path)
No scoring file is in it, and eval/tests/test_p1_release.py passes unchanged (the two code files are in its HIDDEN
set since h1, the protocol in its DOCS set): no file needs a new pin.

What the script does with the patch:
1. After the lock check (unchanged, still first: the run stops when a side's or the pin's uv.lock is not HEAD's) it
   writes a 13-line /bin/sh file named uv into PCB_HOLDOUT_OUT/bin and puts that folder first on its own PATH. Every
   process of the run inherits it: the scorer's commands keep PATH (eval.e2e.child_env), and so does the search (its
   environment copy drops VIRTUAL_ENV only).
2. `uv run python <args>` runs <args> under the runner's interpreter (the repository's .venv), in the caller's folder,
   and returns its exit code. Every other call (`uv pip ...`, `uv sync`, `uv run --with ...`, `uv add`, `uv run`
   alone, `uv run python3 ...`) starts nothing, prints one line on stderr and exits 2.
3. Per call the stand-in appends "start" and then "ok" or the exit code to PCB_HOLDOUT_OUT/uv-standin.log. The
   summary line gets `"uv_standin": {"calls": n, "failed": m}` as its second key; failed = the calls that did not end
   with exit 0 (a non-zero exit, a refused call, or a call killed before its end, as at the search's own time limit).
4. One addition beyond the lead's list: a self-test before the start line. A child process calls `uv run python` once;
   unless that call is the stand-in's (its two log lines are there), the run stops with exit 2. It catches a folder
   that forbids execution, where the next uv on PATH would run instead. Its own call is not counted.
5. The docstring example names router/candidates/joint-search.json@e1d8e17 (4caa5f9 holds version 1's spec).
Name: h2, one line `h2 <release commit> <approved commit> comms/rfc/2026-10-11-holdout-path-uv-standin.md` in
eval/RELEASES beside the lines of e7 and h1.

Can it be done from eval/ alone? By reading, yes: tools/holdout sets PCB_HOLDOUT, PCB_HOLDOUT_OUT, TMPDIR and
UV_OFFLINE and leaves PATH as it is; the job's work folder is bound writable; the search keeps PATH. Not shown by a
reading: that a file in the job's folder may be executed inside the tool's box. No plumbing ran in this step (the
task forbade it), so the first plumbing after a release is the witness; the self-test of point 4 turns a no there
into exit 2 before anything is scored. If that happens I report NEEDS-TOOL with what the tool would need; I do not
work around it.

Checks (informational: mechanism checks outside the tool, with the patch applied in a scratch copy, UV_OFFLINE=1 and
an empty uv cache as in statecheck.py; nothing scored, no hidden board read; records in
runs/referee/holdout-path-uv/, one json each):
- a. PASSED. joint-search-v2 through the path's candidate step on rgb-led_rgb-led-v2: 4 trials, each router status ok
  with a value (v4-spread2 [0, 1, 2], icm4 [0, 0, 1], spread0 [0, 1, 0], spread3 [0, 0, 0]); returned spread3; the
  placed file's sha256 df03181b... equals the stored place-v1 run's; the stand-in's calls 4, failed 0; 71.8 s.
- b. The control is on file and was not run again (statecheck.json: 4 trials, each router exit 1, state 0 returned).
- c. PASSED. placement-v4 (c28ee7c) through the same step on the same board: sha256 d055a3a7... equals the stored
  one; the stand-in's calls 0 (the spec's command is mapped as before).
- d. PASSED. `uv pip install x`, `uv sync` and `uv run --with x python -c pass`, each as a child process finds uv:
  exit 2 each; log start, 2, start, 2, start, 2; no .venv, no lock and nothing in the cache folder afterwards.
- e. PASSED. 41 passed, 0 skipped (eval/tests/test_holdout_place.py, test_p1_release.py, test_holdout.py); 18 of them
  are new: the mapped call (interpreter, arguments with spaces and quotes, the caller's folder, the exit code), 10
  refused forms that start nothing, a call killed with its process group (no process left, counted as failed), the
  search's own kind of start through the runner's command, the self-test against another uv that answers the same,
  the lock check in front, and the totals in main's summary line within its first 100 characters.
- f. Time of the inner command's start in a fresh tree of e1d8e17: the real uv 13.54 s the first time (it builds the
  tree's environment), then 0.04, 0.02, 0.02 s; the stand-in 0.01 s three times; the plain interpreter 0.01 s.

The three points the lead asked for:
(i) What leaves the box. In a real run, nothing new that an agent can read: tools/holdout shows the answer word and
    the board count, and the output with the summary line stays in your private folder, as today. The two totals are
    two more counts in that private line, of the kind it already holds (filter counts, P0 and clean counts per side);
    they name no board. In a plumbing (dev-pool boards, which the agents know) the tool shows the first 240 characters
    of the last lines, and the totals are placed second in the summary line so that they are inside that cut. I read
    no risk there, so I do not offer a "totals in the plumbing only" variant; the script also cannot tell the two
    modes apart today.
(ii) Time. In the hidden test the search gains about 0.01 to 0.03 s per own start against its place-v1 runs, so
    about 0.1 s per board with its 4 trial routings, of a 300 s budget; the 13.5 s first start is paid on place-v1
    before the first board (the suite warms the tree outside any board's time), so it is no gain either.
(iii) Order after an A: the content commit (the patch, all three test files and the canaries in the main tree), the
    RELEASES line, then pcb-ne85, whose PASSED gets a fourth item: on a plumbing with named pool boards the summary
    line shows calls above failed (the candidate's own routings ran), before the one launch.

Not covered, said plainly:
- One board and one kind of candidate were checked, outside the tool's own box.
- In a real run I cannot see the totals. A version whose own starts all fail there for another reason is still
  scored on what it returns; the witness that they run is the plumbing with the same code, not the run itself.
- A candidate that calls uv by its full path, or bare `python`, does not meet the stand-in.
- The router path (eval/holdout.py) is not changed: fr-keepout v21 and the pin start no uv themselves.
- A placer killed at its 300 s cap leaves the routings it started running in their own sessions, as on place-v1; the
  totals are read at the summary and may miss such a late line.

## Expected effect

- Tiers and scores: none. No dev or place-v1 row moves; no stored report changes; the answers on file
  (promote-fr-keepout-v21, gate3-placement-v4) are not touched.
- Hidden test: joint-search-v2's gate 3 run can be launched as the version it is (run 3 of 4 in October).
- Risk: a package could not enter before (no network) and cannot now (every install form is refused before any
  program starts). The interpreter is the one the spec's command already runs under.
- Cost: the content step and the RELEASES line (two short Referee steps), then pcb-ne85 (plumbing, then about an hour).

## Verify

    uv run python runs/referee/holdout-path-uv/make_patch.py --tests   (the same sha256; 41 passed)
    uv run python runs/referee/holdout-path-uv/check.py c d f          (14 s)
    uv run python runs/referee/holdout-path-uv/check.py a              (72 s; PASSED = 2 or more trials with a value)
    git apply --check comms/rfc/2026-10-11-holdout-path-uv-standin.patch
After the release: the plumbing of pcb-ne85 shows `"uv_standin": {"calls": n, "failed": m}` with n above m.

## Rollback

Before a run under h2 nothing depends on it: apply the patch in reverse (`git apply -R`) as its own release line.
After a run, the answer keeps its release name in the report's note; a rollback does not change it.

## Lead note (REVIEW c20261011-192423, 2026-10-11 20:35; the lead's checks and pick; this note takes no letter)

My pick: A, as the Referee's. Way A was my choice at the plan (task pcb-s6zi); nothing I checked speaks against it.

What I checked myself (script and record: runs/lead/review-192423/t.py, t.json):
- The patch file: sha256 3e351d7c..., 316 lines; `git apply --check` rc 0 on the main tree; `patch -p1` on a temp
  copy of HEAD's three files gives the bytes of the Referee's scratch tree; that tree differs from HEAD in these
  three files only; the main tree's eval/, tools/, router/ and scoreboard/ are unchanged.
- My run of the three test files in the scratch tree: 41 passed.
- The stand-in on 9 forms of my own: `uv run python -c ...` passes the exit code on (7), keeps an argument with a
  space and a quote, and runs the runner's interpreter in the caller's folder; `uv run -q python ...`,
  `uv --offline run python ...`, `uv run --directory . python ...` and `uv --version` are refused with exit 2;
  totals 9 calls, 6 failed, as expected; afterwards the folder holds bin/ and the log only.
- What the tool shows an agent (tools/holdout lines 40 to 52): for a real run the answer word and the board count;
  the last 15 output lines, cut to 240 characters, for a plumbing only. So the two totals reach an agent in a
  plumbing only, as the request says.

Three precisions (none changes the pick):
1. "Nothing can be installed through it" holds for uv's own forms. `uv run python -m pip ...` is a mapped form,
   since it starts Python; here it ends with exit 1 (the .venv has no pip). It opens nothing new: the candidate's
   command already runs under that interpreter and can start it itself, the box has no network, and the repository
   is read-only in it.
2. A version that puts a uv flag before `python` (`uv run -q python ...`) is refused, and in a real run it would
   then fall back as silently as today. The plumbing with the same code is what catches it; joint-search-v2 uses the
   plain form (check a: 4 calls, 0 failed).
3. The protocol's "calls above failed" is the minimum. In the launch task (pcb-ne85) I ask for failed = 0 on the
   plumbing's boards, or each failed call named with its cause. The log lies in a folder the candidate can write, as
   the run's row files do: the totals are a witness for our own candidates, not a guard against a hostile one.
Small: the stand-in file has 14 lines, not 13.

Not checked by me: checks a, c and f run again (I read their records); execution of a file in the job's folder
inside the tool's box (tried by nobody; the self-test decides at the first plumbing).
decision: accepted by the human on 2026-10-12

## Recorded (Referee, 2026-10-12 08:35 PDT, task pcb-47ma)

No answer needed. The change you accepted is now written into the list of scorer releases under the name h2, so the
hidden test of the search version can be prepared next (its own task: a rehearsal first, then the one run).

- The line in eval/RELEASES: release commit d12108c234ab7455fd2557f65f2fdf1102386bcc, approved commit
  d12108c234ab7455fd2557f65f2fdf1102386bcc (your commit that holds the accepted change and sets this request to
  accepted; your answer letter A is commit 0a70b4f, one line in STATUS.md). eval/VERSION stays e7.
- What I checked before writing it: the patch file has the sha256 named above and reverse-applies cleanly on the main
  tree; d12108c changed exactly the three files under eval/ that the request names; eval/ and router/ have not changed
  since. Every test under eval/tests passes (330), the broken-board gate flags 21 of 21 with no false positive, and
  the scoreboard tests pass (306 passed, 2 skipped).
- Not run again in this step: the request's checks a, c, d and f (they place and route a board). The witness that the
  stand-in works inside the sealed box is still to come: the rehearsal of pcb-ne85 must show the stand-in's calls
  above its failed calls.
- One side effect, no number touched: one of my own reading tools for the first placement set refuses to run in the
  main tree since the change, because its written rule names the files that may differ and these are not among them.
  Its test skips. A small task of mine (pcb-vb42) rules on it; nothing waits for it today.
