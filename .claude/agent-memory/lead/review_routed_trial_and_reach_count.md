---
name: review-routed-trial-and-reach-count
description: REVIEW of a routed control/treatment trial that comes with a no-routing reach count; recount the reach by the value the mechanism uses, name whose "deleted" a number is, Bash forms refused
metadata:
  type: feedback
---

At the REVIEW of a trial with a reach table, recount the reach myself by the value that governs the mechanism before the
count goes to STATUS; a spec of mine may have defined it too wide.

**Why:** 2026-10-11 (pcb-0suz, see [[plan-routed-trial-for-handoff-reading]]): my spec said "mask margin above the
smallest DSN clearance". The smallest takes in pad-against-pad rules (smd_smd, a quarter of the default), so the builder's
table read 35 of 56 dev-v2 boards. With the smallest untyped clearance (regex `\(clearance ([\d.]+)\)`, the paren closes
right after the number) it was 6 of 56, and the bound on the mean T2 fell from .0393 to .0203. The builder had called its
count an upper bound; the wide definition was mine, and STATUS says so.

**How to apply:**
- PLAN side: define a count by the value the mechanism uses and put the regex in the spec.
- A table column named min_* can hold a file's first value: recount from the files (the column said 190.5, the files'
  smallest was 47.625). The witness that matters (treatment arm at 210 in every DSN) still held.
- Two different "deleted": the row's detail.deleted_copper is the scorer's deleting; legalize.deleted and the per-pass
  counts in router.log are the router's own. Write which one a sentence means; a join on the first says nothing direct
  about the second.
- Margin equal to the clearance is its own class: count it apart and write "not read".
- A pre-fixed rule that reads "anything else" stays that; facts the rule did not weigh go under Next "for the PLAN",
  the decision is the PLAN's.
- A high load reading at a wave's start: compare the directories' file times with the previous wave of the same script
  before repeating the word "foreign".
- Bash forms refused in this session: `for f in $(cat ...)` ("simple_expansion"), awk programs with `$N` joined by `;`
  or a pipe, `echo ====` under zsh. What passes: a python file by Write under runs/lead/<review>/ and one
  `python3 file | cut | head`; `rg -cP` with a backreference for "column 2 equals column 4".
- STATUS from part files: head / sed -n / cat joined by && into runs/lead/<review>/STATUS.new, wc -l, then cp. A ledger
  History line: head -25, the part, tail -n +26, cp.
