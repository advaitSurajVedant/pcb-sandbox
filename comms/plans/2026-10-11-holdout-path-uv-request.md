[joint-search] Request for a release of the hidden-test path: a candidate's own `uv run python` starts must run in the sandbox (patch in a scratch copy, checks, request; no eval/ commit, no launch)

ROLE referee. PRIORITY 0. ONE STEP, about 45 calls. The only item of the step: do not start pcb-g10x or pcb-c674 after it.
Written by the lead at PLAN c20261011-192423 (the decision of pcb-s6zi: way A).

WHY. Gate 3 of the joint-search line needs the hidden test's answer for joint-search-v2 (spec commit e1d8e17). The
launch pcb-ne85 was stopped at its guard on 2026-10-11 19:14 (comms/handoffs/referee/2026-10-11-pcb-ne85-stop.md;
bd show pcb-s6zi): the version starts each trial routing itself with `uv run python -m router.fr_keepout ...`
(router/search/place_search.py, route_value); the sandbox of tools/holdout has no network, UV_OFFLINE=1 and an empty
~/.cache; eval/holdout_place.py maps `uv run python` to its own interpreter only for the spec's command and for the
scorer's pin. Every trial would fail and the search would return state 0 (placement-v4's placement) with exit 0.
Way A fixes this in the hidden-test path, by a release that the human accepts. An eval/ edit is a release: this step
writes the REQUEST and commits nothing under eval/.

INPUTS. The handoff and the bead above; runs/referee/joint-search-v2-holdout/ (uvcheck.py, statecheck.py and their
json records); eval/holdout_place.py and eval/holdout.py (the command mapping, the lock check); eval/PROTOCOL.md
section 10; eval/RELEASES; tools/holdout lines 190-230 (read only, never edit);
comms/rfc/2026-10-11-holdout-place-path.md (the form h1's request had).

GUARD (item 0; if one fails: stop, write which, close nothing).
0a. git status of eval/, router/ and scoreboard/ is empty; eval/VERSION reads e7.
0b. At most ONE tools/holdout call in this step: the bare status (expected: 2 of 4 in October, no job live). No
    plumbing, no run.

WORK.
1. The change, as a patch file made in a scratch copy of the tree (a folder under runs/referee/holdout-path-uv/ or
   $TMPDIR; the repository's eval/ stays byte-identical). Content:
   - For every process the hidden-test placement path starts in the sandbox, a stand-in named uv comes first on PATH.
     `uv run python <args>` runs <args> under the runner's interpreter, as the mapping does today for the spec's
     command. Every other uv call exits non-zero with one line on stderr, so no package can enter this way.
   - The stand-in adds one line per call (ok, or the exit code) to a file in the job's folder; the path's summary
     prints two totals: calls, and calls with a non-zero exit.
   - The existing lock check (the candidate tree's uv.lock against the runner's) stays in front of it.
   - The docstring example in eval/holdout_place.py that names @4caa5f9 becomes @e1d8e17 (4caa5f9 holds version 1's
     spec of the search).
   - Unit tests for the stand-in and for the two totals are part of the patch.
   If the stand-in cannot be put in place from eval/ alone (the tool fixes PATH, the job's folder is not writable
   where it is needed, the candidate drops PATH): do not work around it. Write the request with what the human's tool
   would need instead, and the word NEEDS-TOOL.
2. Checks, all in the scratch copy with the patch applied, each in the foreground and under 10 minutes, under the
   sandbox's uv conditions as statecheck.py set them (UV_OFFLINE=1, an empty cache). One json record per check, with
   PASSED or FAILED, under runs/referee/holdout-path-uv/.
   a. statecheck on place-v1's rgb-led_rgb-led-v2. PASSED = at least 2 trials have a value and the stand-in's ok
      count is above 0. Write the returned setting (the stored run returned spread3; another draw may return another).
   b. The control is on file (statecheck.json: 4 trials, each router exit 1). Do not run it again.
   c. placement-v4 (c28ee7c) through the path's candidate step on one place-v1 board: the placed file's sha256 equals
      the stored one, and the stand-in's call count is 0 (the spec's command maps as before).
   d. `uv pip install x`, `uv sync` and `uv run --with x python -c pass` through the stand-in: each exits non-zero.
   e. The patch's unit tests pass (pytest through tools/q).
   f. Time: the wall time of the inner command's start with the real uv on this machine (the first start in a fresh
      tree, and a second start) against the stand-in's. The request says in one sentence how many seconds per board
      the search gains in the hidden test compared with its place-v1 runs.
3. The request (skill: write-rfc): comms/rfc/2026-10-11-holdout-path-uv-standin.md, the patch beside it as a .patch
   file. It starts with a paragraph "In short: ..." in plain words for the human (CLAUDE.md, "Writing for the
   human"): what it is about and why it comes up now, the exact question, each option with what it changes, gains
   and costs, your pick and why, and what happens without an answer. The options:
   A. Apply the patch as a release of the hidden-test path beside e7 and h1 (name it by the convention of
      eval/RELEASES; eval/VERSION stays e7). No dev or place-v1 row moves. The answers on file are not touched:
      placement-v4 and fr-keepout v21 start no uv themselves.
   B. No release: the builder registers a version 3 of the search that starts the inner router with the running
      interpreter. Cost: one counted builder step, about 62 minutes of your runs for its place-v1 rows, and gate 3 is
      then asked of a version that is not the line's best by the Best rule (against version 2 it can show no gain).
   C. The human gives the tool's sandbox a uv cache: their tool, and it loosens the read-only box.
   Without an answer: the search's hidden test waits, October's 2 remaining runs stay unused, all other work goes on.
   The request also says:
   (i) exactly what new information leaves the sandbox (the two totals) and whether they could tell more than the
       yes or no; offer the variant "totals in the plumbing only" if you read a risk there;
   (ii) the time sentence of check f;
   (iii) the order after a yes: the content commit, the RELEASES line, then pcb-ne85, whose PASSED gets a fourth
        item (the candidate's own routings ran: ok count above 0 on a plumbing board).

DONE WHEN. The request (status: open) and the patch file exist; the patch applies to HEAD's tree (patch -p1
--dry-run in a fresh temp copy); the check records exist; git status of eval/, router/, scoreboard/ and tools/ is
empty; a bd note on pcb-s6zi names the request file; this bead is closed with the links; the handoff is written.
A FAILED check is a result: write the request only if a, c, d and e passed; otherwise close with the word NOT-READY
and what failed.

NOT IN THIS STEP. No eval/ commit, no RELEASES line, no hidden-test call beyond the bare status, no change under
router/ or tools/, no scoring of any version. Nothing here is a result on a board.
BUDGET. 45 calls; the step ends at minute 75 with what exists.
