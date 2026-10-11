---
name: p1-scorer-release
description: placement scorer p1 released beside evaluator e6 (2026-10-10, pcb-0dp) - what p1 is, the 6A byte-equal test and when it must fail, the unrecorded scoring tree of place-v1 runs, and the scratch tools for a text-only release commit
metadata:
  type: project
---

Placement is released as scorer **p1** beside evaluator e6 (option 6A of comms/rfc/2026-10-10-place-v1-release.md,
accepted 77c5561; letter confirmed f2afd0b, eval/VERSION e6 again). Release commit = c7abc45 (the driver's commit
of pcb-0dp step 1); the p1 line of eval/RELEASES was added in step 2 (bead closed 2026-10-10). No place-v1 row
existed at the release. This supersedes "release RFC open" in [[place-v1-release-material]]. Rules:
eval/PROTOCOL.md section 11.

**Why:** two names for two things: a later placement change (P0 by pad shapes, a pad rule) never puts the routing
suites' e6 rows in question, and nothing was run again.

**How to apply:**
- dev-v2, dev-v1 and smoke stay e6 and are scored from a worktree at cce1b7c ([[e1-release-freeze]]); the main
  tree's eval/ differs from e6's by the placement set, so a dev run from it is "informational" by publish.status.
- eval/tests/test_p1_release.py keeps every eval/ file outside the placement set (15 names in the test),
  PROTOCOL.md, README.md, RELEASES and VERSION equal to cce1b7c by git blob id. It fails by design on ANY new or
  changed eval/ file outside that set (a new helper script too): scratch stays in runs/referee/. The next evaluator
  release (e7) must change the test in its own RFC; a placement release edits files of PLACEMENT only.
- A stored place-v1 run does not say which tree scored it: meta.json and the rows carry the scorer constant and the
  pin, not the scoring tree's commit or a dirty flag. Before every place-v1 launch write the tree's commit and
  `git status --porcelain -- eval` into the run folder and the report (PROTOCOL section 11, Limits: without that
  record a run stays informational). A runner edit that records it is a new placement release.
- eval/RELEASES now ends with a non-evaluator line. publish.release_commit looks a name up by a line's first word
  (e6 still found), but anything that reads the LAST line gets p1: scoreboard/tools/tiers_rescore.py stores it as
  "releases_tail" (a record only). Read the evaluator's line by name.
- publish.status cannot print "p1": it returns the meta's evaluator only when it equals eval/VERSION, else an
  "informational" string. No script checks "this place-v1 run counts as p1" (tree = the p1 line's commit, the
  launch record, the pin in every row); the first place-v1 report needs one, outside eval/.
- Refreshing a stored report's status after a VERSION change: print publish.status for every suite of the run
  (runs/referee/p1-release/step2_check.py), set "status" to the bare tool string (scripts read it), put the date
  and the old string in one added key, leave the lines that describe the day of the reading.
- `bd update --append-notes` takes a string only (no file flag): single quotes, text without apostrophes; keep the
  full note as a file in the scratch folder and name it in the note.
- "Clean over the 23" is the report's job: place_suite.summarize counts clean over the rows only; the 23 are the
  suite file's boards with input_t3.n = 0.
- A bead that says "these docstrings and no other edit" means it: stale help strings and test docstrings ("e6
  draft") were left and listed in the note for the lead, to be ordered before the RELEASES line or not at all.
- Before writing a rule into the protocol, check that a stored run carries what the rule needs (here: rg for
  rev-parse in the runner). The gap goes in the Limits text and in the bd note, not into an unordered code edit.
- Text-only release commit in about 40 calls: runs/referee/p1-release/apply_edits.py (exact-once replacements, one
  run), status_strings.py (publish.status of stored runs), neg_check.py (the byte-equal comparison against the
  previous release must name exactly `git diff <prev> <release>`: proof the test can fail).
- Permission check, new refusals: `$?` in a compound command, and a shell heredoc whose body has braces next to
  quotes (write the file with the Write tool instead). See [[bash-permission-check]].
- pytest -q logs through tools/q have no summary line: count from the progress lines (72 a row, the padding of the
  last row gives its length). At this release: eval/tests 277 passed (173 s pinned), scoreboard 107 passed 1 skipped.
