---
name: review-path-patch-request-and-time-measure
description: REVIEW of a Referee request that patches the hidden-test path (a uv stand-in) beside a builder time measure whose word rule had a weak half; one t.py for both steps' checks
metadata:
  type: feedback
---

REVIEW c20261011-192423. Both steps checked by one script (runs/lead/review-192423/t.py, one JSON line, about $0.2),
all edits by one apply.py (asserts on line heads first). Related: [[review-tool-patch-in-request-and-missing-input]],
[[review-hidden-test-not-launched-inner-uv]], [[plan-decide-hidden-way-and-router-bound-measure]].

**Patch in a request (Referee's scratch worktree left in place):**
- sha256 + line count; `git apply --check` and `--numstat` on the main tree; temp copy of HEAD's files by
  `git show HEAD:<f>`, `patch -p1 -s -i` with cwd = the temp folder, byte compare with the scratch tree;
  `git -C <tree> diff --name-only <HEAD> -- eval router tools scoreboard` = exactly the patch's files.
- Tests: `[sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", ...]` with cwd = the tree (not `uv run`
  there: it would build a .venv in the tree). Then `sys.path.insert(0, tree)`, import the patched module, try forms
  of my own.
- **Why:** my own forms found what the request's list did not say: a stand-in that "refuses everything else" still
  maps `run python -m pip` (it starts Python), and refuses a flag before the mapped word (`run -q python`).
- **How to apply:** the argument for such a change is "no new capability" (same interpreter as the candidate's
  command, no network, read-only repository), not "nothing can be installed". A refused form means a silent fallback
  in a real run, so the launch bead's plumbing item asks failed = 0 or each failure named, not the protocol's
  minimum "calls above failed".

**Word rule with "below the band of two stored runs" (my rule, pcb-0m6o):**
- Under no effect a third run falls below both on about 1 board in 3. The word read TIME-PARTLY with 5 of 6 below,
  but 3 margins were 1 connection and one of those rows ended by itself before the old limit (297 s).
- **How to apply:** at the PLAN give such a half a margin (the two runs' spread) and count only rows whose wall time
  went past the old limit. State sums (338 against 370 / 358) beside the count.

**Small traps:**
- Two `git status` calls (main tree, scratch worktree) in one command without labels looked like eval/ was modified
  in the main tree: print a label before each.
- `??` entries like .bashrc or .claude/loop.md in git status are the sandbox's /dev/null mount points
  (`crw`, owner nobody), not files: nothing to report.
- A Referee who files a request creates a role:lead bead; when my decision bead already is the tracker (the launch
  depends on it), close the new one as a duplicate and note the tracker.
- No backticks in `bd note` text inside double quotes.

**Cost:** token report 2026-10-11: lead 116 of 224 list dollars (2.6M output tokens, 59 runs); STATUS.md 77k
characters. I wrote the same facts three times (STATUS paragraph, ledger note, request note). **How to apply:** REVIEW
paragraph at most 1500 characters, details once in the ledger note; the lead bead "Cut STATUS.md back to one page by
script" does the cut by markers, never a rewrite from memory.
