---
name: review-two-measurement-steps
description: REVIEW of a wait cycle whose builder and Referee steps were both measurements (a class table, a draft rule plus its count); what cost tokens and what the checks missed on 2026-10-10
metadata:
  type: feedback
---

REVIEW of a cycle with two measurement steps and no routing (c20261010-122653: pcb-9d1's T3 class table, pcb-n03's
first-fit rule and fit count).

- The first note of a methods.md Notes section is one line of about 9000 characters: `Read offset <section> limit 4`
  costs more than the rest of the REVIEW's reads together. **Why:** the Edit only needs an anchor, and the file is
  already Read (limit 70). **How to apply:** take the anchor with
  `rg -n -o '^- REVIEW c[0-9-]+: .{90}' comms/plans/methods.md` and insert the new note above it.
- An implementer may add a reading of its own under the one I fixed in the bead (the second scan's rows 0.5 mm
  apart). **Why:** the option text of the RFC decides, not my bead. **How to apply:** read the rule in
  `git show <commit> -- <file>`, set it beside the option's own sentences, and write both readings with their
  owners in the ledger and in the [human] line of STATUS Next; neither accept nor undo it in REVIEW. The release
  request carries both.
- A class table whose counts match another file's count (11 never-clean boards, 11 boards with all_errors above 0)
  is not yet the same set. **How to apply:** one `jq -R -s` over the table that lists the boards where the two
  conditions disagree; an empty list is the check. Count files: read `.[0] | keys` in the same jq (the key was
  `.fits`, my first count with `.fit` gave 0).
- Timing fact for the next wait PLAN: under e6 one A/A pair (dev-v2 then dev) took about 100 min (09:42, 11:22,
  13:03 by folder times), so 3 pairs end about 5 h after launch. A suite folder's mtime is its last entry (the run's
  end); the newest board folder's mtime is that board's start. See [[wait-cycle-tasks]] and [[load-beside-verdict-job]].
