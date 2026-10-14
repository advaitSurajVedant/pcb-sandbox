---
name: apply-reviewed-eval-patch
description: Put a patch that the lead or the human has approved by sha256 into eval/ with nothing else changed, and prove the tree holds its bytes and all tests pass
roles: [referee]
created: 2026-10-11
verified_by: [pcb-g10x]
---
## When to use
- [apply-reviewed-eval-patch-1] (+0/-0) A patch file P for eval/ was built and tested in a scratch tree, its sha256 was shown to the lead or the human, and the yes has come. Not for building the patch, and not for the RELEASES line (that names this step's commit, so it is the next step: playbook cut-evaluator-release).

## Steps
- [apply-reviewed-eval-patch-2] (+0/-0) Guards, one call: `git diff --stat <base> HEAD -- eval/ ; git status --short eval/ ; sha256sum P ; git rev-parse HEAD`. Both git outputs empty and the sha256 equal to the approved one, else stop with a note and rebuild the patch at the new HEAD; force nothing. One exception in the first output (lead, REVIEW c20261013-161258, from the dry run of pcb-n0h7 step 3): eval/VERSION alone may differ from the base when the patch is a release, and then it must read the release's own name (the human's approval writes it before the apply; a release commit must hold its name there); with the old name in it, do not apply, wait.
- [apply-reviewed-eval-patch-3] (+0/-0) No hidden-test job live: read the launch bead's notes with `bd show <id>` for a line that starts HIDDEN TEST LAUNCHED without a later ANSWERED or ERROR. Do not call tools/holdout to find out.
- [apply-reviewed-eval-patch-15] (+1/-0) BEFORE the apply, a baseline: `tools/q uv run pytest -q scoreboard/tests --junitxml=<step dir>/scoreboard-before.xml` (about 5 s). A test red here is HEAD's, not the patch's: tests that read the committed HEAD (e.g. test_decide_place_v1_e7::test_the_tree_guard_passes_on_HEAD) go red at the human's eval/VERSION commit, which a dry run with an uncommitted version file cannot see (pcb-n0h7 S4a attempt 1, 2026-10-14). If any is red, stop before applying and ask the lead whether that list is accepted as expected-red; do not apply and undo. Once accepted (REVIEW c20261014-121814): after the apply, the patched failed set must EQUAL the baseline's, ids AND messages; `python3 runs/referee/pcb-n0h7/s4a2/junit.py <before.xml> <after.xml>` prints both sets, the clause and the equality (pcb-n0h7 S4a attempt 2). runs/ is not kept by git: if that script is gone, compare the sets of (classname::name, failure message) from both files with xml.etree in a small script written by the Write tool (inline braces in bash are blocked).
- [apply-reviewed-eval-patch-4] (+0/-0) `git apply --check P`, then `git apply P`, each as a plain command. No output means it passed.
- [apply-reviewed-eval-patch-5] (+0/-0) Tree against scratch: `git status --short eval/ ; diff -r -q eval <scratch tree>/eval -x __pycache__ -x .pytest_cache`. Only the patch's files are listed and diff prints nothing.
- [apply-reviewed-eval-patch-6] (+0/-0) `tools/q uv run pytest -q eval/tests` (about 3 minutes). While it runs, write the note text to a file under runs/referee/.
- [apply-reviewed-eval-patch-7] (+0/-0) The patch's own check (for a suite: `uv run python -m eval.<builder module> --check`, JSON reads check true, changed []), and `git apply --check` of every other patch that waits for an answer.
- [apply-reviewed-eval-patch-8] (+0/-0) Note on the bead: `bd note <id> --file <note file>`, starting IN TREE or PATCH ONLY, with the patch sha256, the test count and each check.

## Verify
- [apply-reviewed-eval-patch-9] (+0/-0) After the tests: `git status --short eval/ ; git apply -R --check P` lists the same files as before and prints no error: the tree still holds the patch's bytes and the tests wrote nothing into eval/.
- [apply-reviewed-eval-patch-10] (+0/-0) The pytest log has dots only (no F, E or s) and exit 0; count the dots, the quiet log has no summary line. `git diff --stat` on the files the release must not touch is empty.

## Pitfalls
- [apply-reviewed-eval-patch-11] (+0/-0) `git apply --check P ; echo "rc=$?"` is refused as a whole by the shell check ($ forms). Run the plain command; an error would be printed.
- [apply-reviewed-eval-patch-12] (+0/-0) A red test or a failed check: `git apply -R P`, `git status --short eval/` empty again, note PATCH ONLY with the error lines. Do not mend the patch in the tree.
- [apply-reviewed-eval-patch-13] (+0/-0) A lead's line such as "claim the next bead if this ended within 15 calls" counts every tool call of the step. Chain the guards with `;` and send independent checks in one message, or the opening eats the line (pcb-g10x: call 18).
- [apply-reviewed-eval-patch-14] (+0/-0) Keep the scratch tree until the driver's commit of the step exists; the lead's review may run tests in it.
