---
name: review-ledger-surgery
description: Trim long STATUS / methods.md lines at REVIEW without retyping them (byte-offset cut + head/tail + cp), and read a live A/A job as lead (heartbeat, worktree rows, no ps, no taskset)
metadata:
  type: feedback
---

Keep STATUS Now and the methods.md table short at every REVIEW: move a row's older notes to "Notes per line"
instead of prepending to the cell forever.

**Why:** on 2026-10-10 the token report had the lead at 98.50 of 176 list dollars a day (59 runs). The Now section
(14 long lines) and two table rows (10 kB each) were loaded at every session start and every PLAN / REVIEW.

**How to apply:**
- Do the Edit-tool edits first (new note at the cell's start, by a short unique anchor). A cp over the file comes
  last: after it the file needs a new Read before any Edit.
- Row cut, no retyping: `head -n N file | tail -n 1 > runs/lead/mN.txt`; `rg -b -o "<anchor>" runs/lead/mN.txt`
  prints the 0-based byte offset K = the number of bytes to keep; check with `cut -bA-B`. New row =
  `cut -b1-K | tr -d '\n'` plus a closing file ("Older notes ...: under Notes per line. |"). Moved tail =
  `cut -b<K+1>- | rev | cut -b3- | rev` (drops the row's " |"). Assemble with head / tail / cat into
  runs/lead/M.new, check (wc -l, `rg -c "^\| "` = 7 table rows, `rg -n "^## |^### "`), then cp.
- The Write tool drops a trailing space: take "- " from an existing bullet (`cut -b1-2 | tr -d '\n'`).
- STATUS: Write the new Now to runs/lead, then `head -n 3` + cat + `tail -n +<line before ## Results>` + cp.
  Marking Next at REVIEW: head -n <Risks end> + a 3-line file + `tail -n 2` (lead and human lines).

Live A/A job, read as lead without a status call: `runs/jobs/<id>/heartbeat` mtime = alive; rows are in
`runs/wt/<job>/runs/eval/<id>/<suite>/results.jsonl` until the run ends (eval/jobs/aa_runs.py copies them to the
main runs/eval then); boards go one at a time, so a load of about 1.2 is normal. ps / pgrep in my sandbox do not
see host processes (no evidence either way). taskset is refused in my shell, so I run no pytest beside a bar job:
the builder's next step notes the suite's exit code. Related: [[env-facts-for-planning]], [[wait-cycle-tasks]].
