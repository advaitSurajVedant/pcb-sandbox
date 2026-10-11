---
name: review-release-request
description: REVIEW of a Referee's release request (options RFC) and of a builder count that feeds one of its options; plus a load burst seen from the REVIEW itself beside a live job
metadata:
  type: feedback
---

A release request is reviewed from its files, and what I add goes into the request as a marked lead note at its
end (comms/rfc/ is open to every role), never by editing its options or defaults.

**Why:** on 2026-10-10 (REVIEW c20261010-153610) the place-v1 request came back with a sixth option of the
Referee's own (the release's name: e6 + scorer p1, or e7), and its option 2B quoted the builder's "17 of 21" while
the same rows gave 18 under the other reading (pads of one net touching). The human answers by letters from that
file alone, so a count with two readings and the cost of each letter belong there, not only in STATUS.

**How to apply:**
- Recompute: board count (jq of the suite file), hashes (sha256sum), the pin line, `git diff --name-only <release>
  HEAD -- eval/ | wc -l`, and the Referee's check file by jq (its keys first: `map_values(type)`; a "16 files"
  sentence over a stored set of 15 = name the missing file and rg who imports it).
- An option the Referee added: read the code lines its default rests on (here publish.py's lookup by a line's
  first word) and rg every reader of the file it would change; write what each letter costs the plan (which
  stored rows run again, hours from the job record). Set no default against the implementer's.
- A builder count "pass if only X fail" hides a class rule: when the touching class splits (same net / different
  net), give both counts from the table's "other reason" column and the stored row of the board that flips. In the
  next spec the done-when names both.
- A request that edits an eval/ module: `rg -n "from eval import" router --glob "*.py"` first. The router imports
  eval (geom, metrics, drc) from the tree it runs in, and the two harnesses build that tree differently:
  eval/jobs/aa_runs.py (dev suites) = worktree at the RELEASE commit with only router/ restored to the candidate's
  commit, so a "frozen" router reads the new eval code; eval/e2e.py tree() (place-v1's pin) = router/ at the pin
  commit and eval/ at the pin's own eval commit, so it keeps the old code until the pin moves (a new series).
  On 2026-10-11 the pad-model request (option A) left one router commit running with two pad models; the request
  did not name it. Write it in the lead note with the file:line pairs, plus any other pending change that would
  need a new pin (one new series instead of two).
- When the request's "X does not wait" contradicts my last PLAN's order: both sentences into Risks, the bead's
  state by `bd list -s deferred -l role:referee`, the choice left to the PLAN.
- A measurement step that took 3 minutes (registry/tokens.jsonl wall_s): `find <its work dir> -type f -printf
  "%TT %s %P\n" | sort | head` and `| tail`, plus `| wc -l` (files = boards x files per board), shows whether the
  runs happened inside the step. `$?` in a Bash command asks for approval (no shell variables).
- Load from inside a REVIEW: the second `uptime` can show a burst no step explains (13.7 two minutes after 1.4).
  Readings 10 s and 90 s later give its end (fit of the 1-minute value); `find <repo> -path runs/wt -prune -o -path
  .git -prune -o -type f -newermt A ! -newermt B` shows whether any repository process wrote then (none = the job
  itself or a process outside the repository; say so, name no cause). Folder names and times of the job's worktree
  give the boards opened in the window. Reading /proc/pressure/cpu asks for a permission; runs/state/load.tsv gets
  a line every 11 minutes, so the per-CPU answer is the next PLAN's. Related: [[load-beside-verdict-job]].

## Index line as of 2026-10-11 11:55 (moved here whole to keep MEMORY.md small)
- [REVIEW of a release request](review_release_request.md) — my facts go in a marked lead note at the request's end; an option the Referee added: read the lines its default rests on, write what each letter costs; a "pass if only X fail" count with two readings gets both; load burst seen from the REVIEW: 3 uptime readings + find -newermt window, name no cause; a request that edits an eval/ module the router imports: aa_runs worktree gives the frozen router the NEW eval, the place-v1 pin keeps its own eval commit (two models under one router commit); a 3-minute measurement step: work-file times + count as witness
