---
name: release-accept-version-bump
description: PLAN that finds "human: request accepted (eval/VERSION = eN)" on an options request whose default keeps the old release — what the dashboard did, what stops counting, what to ask and what the roles do meanwhile
metadata:
  type: feedback
---

When a release request is accepted, compare the new eval/VERSION with the request's DEFAULT for the release's name
before planning any release step. If they disagree, ask the letter; plan nothing that depends on the name.

**Why:** on 2026-10-10 16:30 the human answered the place-v1 request with a bare "accepted" (= every default, 6A:
evaluator stays e6, scorer p1) and the dashboard's approval set eval/VERSION to e7. The dashboard offers and writes
the highest eN a request names whenever the text mentions eval/VERSION (tools/pcb release_in, lines 2015-2024;
written at 1953), and e7 stood only inside the non-default options 6B and 6C. The file alone did not say the human
chose B or C, and B against C was about 7 hours of re-runs.

**How to apply:**
- Writing or reviewing a request that mentions eval/VERSION: a higher eN may appear only where the default wants
  that release (say "a new evaluator name" in the other options). Check with
  `grep -oE '\be[0-9]+\b' <file> | sort -u` before the handoff.
- VERSION ahead of RELEASES: eval/baselines/publish.py lines 52-53 give "informational (evaluator differs from
  eval/VERSION)" for every run labelled with the old release when the main tree is the root; tools with
  --eval-root read the release tree instead. So: no bar, no champions.json, no release commit, nothing new under
  Results as counting, until the letter.
- The question is a short request of my own with ONE proposal for a bare accept (the request's default and the
  implementer's reason), the other letters under "if you want otherwise, answer", and what each costs in hours.
  State which earlier options I take as accepted. No bead names the request file (STATUS Next does).
- Referee step meanwhile: readings of stored rows that hold under every letter, in a NEW one-step bead with a
  clean spec (not a note at the end of a 12k-char notes field), plus "print the status string and list which
  tools read which file", appended by the Referee as a marked note to my request. The bead whose next step builds
  the bar: note, status open, bd defer.
- A snoozed bead can wake during the PLAN (pcb-eur at 16:32): run bd ready again before choosing the referee
  step, and snooze what cannot run now.
- PLAN that finds the letter answered (2026-10-10 17:26, f2afd0b: bare accept = my proposal, VERSION written
  back): `cat eval/VERSION`, then `git diff --stat <commit at which that release's rows last counted> HEAD -- eval/`
  (empty = stored rows stand where they stood; I cannot run the status tool, inline python is blocked). With that
  a waiting gate reading is decided AT THIS PLAN (ledger row, History, Now), naming what is not printed; the
  status print is item 0 of the Referee's next step and "informational" there reopens the decision at the REVIEW.
  A report's stale status line is refreshed in a step that is not the release commit (rollback = revert).
- A release under a new name is 2 referee steps (content, committed by the driver = release commit; then the
  eval/RELEASES line that names it) and the first run launches in a third (gpu-run wants eval/ equal to HEAD).
  So the release goes before a bar step when the active line's gate waits on the suite; the bar step (no routing)
  goes beside the first job. Spec restates the request's change list and names the request by title: an RFC
  filename in a bead gets the bead auto-closed.
- A bare "accepted" under a [human] STATUS line with several items = the defaults the note names; a question in
  it stays unanswered. Say both on the next [human] line.
- PLAN that finds VERSION = eN EQUAL to the request's default (2026-10-11 07:36, the pad-model request: e7 stood
  only inside default A), a second request accepted as "change applied by Claude" (the human's commit put the h1
  patch into eval/) and a scoring job that ended under the old release 2 minutes earlier: no letter to ask.
  Checks, each its own Bash call (a compound with `$?` or `echo =====` is refused): `git apply --check <patch>`
  passes = not in the tree yet; `git apply --check --reverse <patch>` passes = in HEAD as written. Then:
  (1) the release's content step is the Referee's only in_progress bead and its spec says "a step that cannot
  finish leaves eval/ as HEAD has it" (the driver's commit of that step IS the release commit);
  (2) rg the eval tests for a pin on the old release's bytes (eval/tests/test_p1_release.py pins every file outside
  the placement set to e6) and name that file in the spec: the accepted change list did not;
  (3) the finished old-release run gets ONE verdict, under the new release (stored boards scored again in the
  release's rescoring step, its fixed re-run set in the fresh-run job), written as a decision with the cost of a
  full re-run on the [human] line; its bead stays deferred (the spec's own VERSION guard stops it);
  (4) write how the month's hidden-test runs will be used on the [human] line before the launch PLAN.
  STATUS at 61 lines after a dashboard answer line: apply.py with asserts on line starts, join two Risks bullets of
  one topic, keep the answer line and put "[reply from the lead]" under it. Cost: about $2.4 of 4 (the two request
  files read whole were $0.15; program.md lines 83-176 $0.10).
- No builder task is still right when both lines wait on Referee rows. See [[wait-cycle-tasks]],
  [[review-release-request]], [[hidden-test-planning]].

## Index line as of 2026-10-11 11:55 (moved here whole to keep MEMORY.md small)
- [Release accepted, VERSION bumped past the default](release_accept_version_bump.md) — dashboard writes the highest eN a request names; compare with the request's default; e6 rows read informational; ask the letter (one proposal), no bar or release commit meanwhile; new one-step bead for readings; bd ready again (a snooze can wake mid-PLAN); letter answered: git diff --stat <commit where the rows last counted> HEAD -- eval/ empty = decide the waiting gate at that PLAN, status print = item 0 of the Referee's step; a new-name release = 2 referee steps + launch in the third; bead names the request by title (RFC filename = auto-close); bare "accepted" under a multi-item [human] line = the note's defaults; VERSION equal to the default + a patch the human applied + a job ended under the old release: git apply --check / --reverse, content step with a no-half-release rule, the test that pins the old bytes, one verdict under the new release, hidden-test run order on the [human] line
