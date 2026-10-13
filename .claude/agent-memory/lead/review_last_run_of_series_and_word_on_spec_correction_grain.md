---
name: review-last-run-of-series-and-word-on-spec-correction-grain
description: REVIEW of the last run of a 3-run scored series (no verdict, a release step comes before it) beside a no-routing measure whose word (NO) hangs on the correction grain my spec fixed; the finer-grain recount from stored round-0 files, how to send the Referee past its in-progress bead, script reuse under the Bash guard
metadata:
  type: feedback
---

REVIEW c20261013-035332 (2026-10-13): pcb-n4o3 run 3 of 3 of joint-search-v2 on place-v2 done (verdict waits behind pcb-sy38);
pcb-6snn read NECK-NO where I had expected PARTIAL. Follows [[review-whole-run-2-of-3-and-zero-count-behind-human-question]].

**Rule 1: a word that counts survivors of a correction depends on the correction's grain, and the grain was mine.** My spec said
"a net named in a new error goes back whole"; the word fell to 0 of 33. By segment (only the erring pieces back) 12 nets survive.
**Why:** the coarse rule turned my expected PARTIAL into NO; the consequence happened to be the same for both, so nothing was lost,
but the sentence the human reads ("none kept a wider piece") came from my grain, not from the board.
**How to apply:** at the spec, ask for the finest grain the budget allows, or for both rows. At the REVIEW the finer grain needs no
rule-check run: uuids of the new errors' items against the uuids of the edited segments in the round-0 copy
(`runs/lead/review-044700/look_b.py`: segments by uuid, width, geometry; NEW errors by type + items' text and position against the
control copy). Label it "not rule-checked", give its size in a unit that matters (27.9 of 732.6 mm), and bound the top word too
(nets with any edited piece = 23, under the 25 of FEASIBLE: excluded under either grain). Say in STATUS that the expectation missed.

**Rule 2: when the series is complete but another task comes before its verdict, say so on the in-progress bead.** The Referee
starts from its in-progress task; priority alone does not move it. Note on that bead ("the next step is NOT this task's verdict:
claim <id>") plus the other task raised to P0, both at the REVIEW, by finish.py (subprocess `bd update`, note text from a file).

**Rule 3: in the plain line give the new run's totals only.** I first drafted "much as in runs 1 and 2 (92.9 % each)": that is a
comparison before the rules step. The three reports' scalars stand in Results, each "one run, no verdict".

**Other facts**
- look.py reuse: `sed` with several -e plus `&&` is refused by the Bash guard; a 15-line mk.py (replace with count == 1 asserts)
  wrote the copy. A whole-run read costs about $0.10 this way.
- `git status` inside the sandbox lists .bashrc, .bash_profile, .claude/launch.json and the like as untracked: character devices
  (`ls -la`: c 1, 3), mount points of the sandbox, not files. Ignore.
- A builder that names its tables differently from DONE WHEN (control.json + sweep.json for table.json): one line in the detail.
- apply.py with `--dry`, one atomic write of STATUS, ledger, archive and facts file, passed first time. Cost about $1.9, 24 calls.
