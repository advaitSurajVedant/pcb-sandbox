---
name: review-repeat-check-mine-and-patch-copy-run
description: REVIEW where a builder data step ended NOT-BUILT on a byte-repeat check of my own spec (pcbnew random ids), beside a Referee release request with a patch I checked in a temp copy of eval/
metadata:
  type: feedback
---

Never order "convert twice, hashes equal" on a file pcbnew saves. pcbnew gives a fresh random id to every item
without one and writes items in id order, so two conversions of one board never hash the same; fixed.json and the
project files do repeat. The repeat check that can pass: fixed.json and project files equal, board files equal as
line multisets with EVERY uuid-form token masked (a mask of quoted ids only misses `(path "/<id>")` lines and calls
a board different).

**Why:** REVIEW c20261011-180018: pcb-jm6r (place-v2's files) ended NOT-BUILT by the word I had fixed, although all
36 boards converted with 0 errors and the content equalled the stored conversion on 36 of 36. One builder step lost
and a reply to the human corrected. The first suite never met that check: scripts/place_v1_build.py copies the 5
files from runs/builder/pl (place-v1 = pl on 35 of 35 by my hash).

**How to apply:**
- "As the first suite was built" in a spec = the same verb its build script uses (read the write() function, here
  shutil.copyfile from the stored conversion), not a fresh run of the conversion.
- A word's failure branch must not be reachable by a property of the tool: give item 0 the check on one board with
  a "classify by mask and go on" branch, or say what kind of difference fails.
- data/boards/ is git-ignored: `git status --short data/boards/...` shows nothing. Witness = ls + my own sha256 of
  the SUMS lines. data/boards/placement holds a `.claude` stub folder: iterdir counts 36, the suite has 35.
- Patch of a release request, checked for about $0.15 (runs/lead/review-182300/t.py, run with `uv run python`):
  subprocess `git archive HEAD eval` into tar under $TMPDIR; `patch -p1 -s -d <copy> -i <patch>`; the touched files
  against the Referee's scratch tree; `sys.executable -m pytest eval/tests/test_compare.py` with cwd = the copy and
  the module's __file__ asserted; one changed line put back to see tests fail. Request diff = patch: the text
  between the first and last fence after "## The diff", read BEFORE my lead note is appended. The Referee's
  build_request.py --check passed before and after my note (run both); a lead note must name no new eN
  ([[release-accept-version-bump]]).
- apply.py: every assert before the first write_text (an index assert after insert + del failed; nothing was
  written only because STATUS's write came after it). After `insert(i)` and `del [j]` with j < i, indexes above j
  are one lower.
- The lead cannot ask the hidden-test tool, but runs/state/load.tsv's per-CPU columns show whether the job's CPUs
  (0-7, 16-23) are busy; a load reading beside the live job goes to the Referee as a bd note on the launch task.
- `bd note <id> "text"` passes only as a single command; three chained with && asked for approval.
