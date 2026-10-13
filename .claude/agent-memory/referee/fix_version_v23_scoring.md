---
name: fix-version-v23-scoring
description: pcb-h8bb CLOSED (fr-keepout-v23 on dev-v2 under e7 against the line's best v22 = line_gain yes) - the verdict, what it rests on, the tools to copy for the next fix version, and what the launch and verdict steps taught
metadata:
  type: project
---

pcb-h8bb scored fr-keepout-v23 (router 4e90a05 = v22's command + --grid-rules) against the LINE'S BEST v22, not
against v21's bar. CLOSED 2026-10-12 22:40: line_gain YES (rule 1: mean T2 over dev-v2's 56 real boards .965031
to .974970, +.009939 against a needed +.008742; rule 3: mearm-base-pcb_ServoPCB .571429 to 1.0 in both rows, no
fall; rule 2 strict no). Rule A against v21's bar read "promote, pending hidden test" as a comparison only: no
hidden-test call, champions.json untouched, nothing promoted (what the yes means for the line is the lead's).
Report scoreboard/reports/2026-10-12-fr-keepout-v23-e7.json and .md; folder runs/referee/fr-keepout-v23-e7/
(prep.py, the notes, job1-record.json, verdict-summary.json, verdict-boards.json, reading.json, load-labels.json,
load_labels.py). Handoff comms/handoffs/referee/2026-10-12-pcb-h8bb-verdict.md.

What the yes rests on (said in the report's reading, labels only): both rules rest on ONE board (without mearm the
table reads +.002328 against a needed +.006953); the rise is inside 2 SE of rule 1's margin; v22's side is one
stored row a board from the day before, not interleaved; no off-switch check was run.

Rulings that shaped the verdict (item 0 note on the bead, older than any v23 row):
- The re-run set is ALL 56 dev-v2 boards (pass 2), in the same job as pass 1 and dev-v1.
- A v23 board's T2 = the mean of its two rows; v22's = the mean of its stored rows (one, two on its six boards).
- Rule 2 counts strictly (boards whose clean status flipped in v21's 3 runs do not count; the as-written reading
  is printed beside it); rule 3 needs BOTH rows; "rule 1 not settled" (rise within 2 SE of the margin) is a
  label only, printed only when rule 1 alone decides.
- No row is dropped or replaced for load, no third route. Load is a label beside the word.

**Why:** "the boards that changed" is known only after pass 1 is read, which costs a second launch and a third
step; re-running every board fixes the set with no look at a score, for about 75 min of machine time.

**How to apply:**
- For the next fix version scored against a line's best with one stored run: copy prep.py, put both passes and the
  guard suite into one aa_runs.py job (about 160 min), and write the two-rows reading before the launch. Copy
  verdict_v23_e7.py (steps rules, verdict, report; --check; --cfg FILE runs a made-up tree through main). See
  [[fix-version-verdict]], [[fix-version-launch]].
- The verdict step with a frozen tool took 25 calls: status, hashes, verdict --check, verdict, facts for the
  reading (summary fields by jq, load_labels.py), reading.json, report --check, report, tests, close, handoff.
- A verdict tool built while its job runs: the job's exit code is read inside the tool BEFORE the candidate's
  paths are used, and a test deletes the candidate's folders to prove it. Text written after the numbers goes
  into a side file (reading.json) that the report step reads, so the frozen hash holds at the verdict step.
- Before writing the reading, recount the mean without the largest-rise board (jq on verdict-boards.json): it
  says in one line whether a yes rests on one board. Write only what was verified; soften the rest.
- "Which rows ran under load": rows carry no time field. load_labels.py reads each board folder's file times
  (s0/input.kicad_pcb = start, the next board's start = row written); row order plus runtime_s is a lower bound.
- E0: e7 suite runs keep routed boards and tier vectors, no KiCad DRC JSON (no e0 folder); the gap is the
  deferred task pcb-37dp. Say it under not_checked until that task is done.
- Board ids in constants are the full ids (pcbench__...); the lead's notes use short names.
- An existing file needs a Read before Write or Edit: memory files and MEMORY.md cost 4 calls at a step's end.
- A launch step cut off by the session limit costs a whole re-orientation. Put the launch conditions and the
  launch right after the trial, before any note polishing; the note can follow.
- `pgrep java` in a Bash call is blind (own process namespace); `cat /proc/loadavg` was refused in
  2 of 3 calls of this step (once after a `cd`, once without; cause not found): use `uptime`, it always works. See [[sandbox-pid-namespaces]], [[bash-permission-check]].
