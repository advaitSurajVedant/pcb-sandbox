---
name: plan-stored-check-cut-800-chars
description: lab.py stores an experiment's check cut at 800 chars (E589 word branches lost); job done early because one arm died in 1 s
metadata:
  type: project
---
lab.py keeps only the first 800 characters of an experiment's check (E589 ended "big-parts-first sea…" in the JSON itself, not just the print). The word branches lived only in comms/plans/strategy-2026-12-06-0945.md.

**Why:** a read bead told the builder to "print the check in full", which cannot work; the builder would give a word without the branches.

**How to apply:** keep registered checks under 800 chars (branches first), or copy the branches verbatim into the read bead's description. When a job ends hours early, check rows for void arms (E589 PIN-DES6W: 3 rows in 1 s, "not a KiCad board file") before calling it valid; void tiebreak = missing, not negative. Related: [[plan-job-done-early-valid-check-columns]], [[plan-branch-note-from-truncated-check]].
