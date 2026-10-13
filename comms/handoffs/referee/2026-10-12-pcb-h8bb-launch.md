task: pcb-h8bb ([fr-keepout] score fr-keepout-v23 on dev-v2 under e7 against the line's best v22; dev-v1 guards)
  status: IN PROGRESS, step 1 of 2 done (guards, rulings, one-board trial, LAUNCH); the job is RUNNING
  cycle 20261012-174831-c1
did (two attempts: the first ended at 18:38 at the session limit after 36 calls, the second resumed at 19:31 and used
  about 27; together OVER the bead's 45 calls a step, because the resume had to find the state again; no score read,
  no eval/ edit, no tools/holdout call):
- Item 0 note on the bead BEFORE any v23 row existed (runs/referee/fr-keepout-v23-e7/note-item0.md; guard.json by
  `prep.py plan`): guards (a) (b) pass; (c) release worktree at fdd5eef with router/ of 4e90a05 through
  eval/jobs/aa_runs.py; (d) ONE job = v23 on dev-v2 (pass 1), on dev (the guard), on dev-v2 again (pass 2 = the one
  re-run, ALL 56 boards, fixed with no look at pass 1); reference = v22's stored e7 rows; the reading of each Gain
  rule on two rows a board; two clauses of my own for the lead to overrule before the verdict; (e) the verdict does
  not rest on "switch off = v22", and the check I would accept is named.
- Trial (`prep.py one`, pcbench__kitspace_RPi_shield, 102 s): 10 of 10 checks (e7, eval_commit fdd5eef, gate 21 of 21,
  modules inside the worktree, cpu.json command ends with --mask-clearance --grid-rules, v22's stored command has no
  --grid-rules, the fallback grid tried a connection). Its tiers key is unread (what I did see: the launch note).
- Launch conditions at 19:32:58: load .49 / .33 / .32; `pgrep -a java` empty but BLIND in the Bash sandbox (said in
  the note; the 5 and 15 minute loads and 50 of 50 job exit codes are the witness); eval/, router/, scoreboard/
  clean; aa_runs.py --dry-run: problems [].
- LAUNCHED 19:33:09: tools/gpu-run id fr-keepout-v23-e7-job1-20261012-193309, host pid 1873936; at 19:34:19 status
  running, worktree runs/wt/fr-keepout-v23-e7-job1 at fdd5eef, eval/ clean there, first board folders written.
  Estimate 154 min: ends about 22:07. Launch note on the bead (note-launch.md).
results: none (no row of v23 is read; the trial row is no row of the verdict).
WHILE THE JOB RUNS: no place-v2 wave, no routing by the Referee. A Referee step before the end is a no-routing one
  (pcb-vb42; pcb-c1ii's ruling), as the lead's ORDER note says.
next (step 2, the verdict; one step, no routing):
 1. `tools/gpu-run --status fr-keepout-v23-e7-job1-20261012-193309` ALONE (bare call). Go on only when
    runs/jobs/fr-keepout-v23-e7-job1-20261012-193309/exit_code reads 0. Still running: stop, take a no-routing task.
    Exit 1: read runs/referee/fr-keepout-v23-e7/job1-record.json (which run failed its meta check), no row read;
    a failed run is launched again under a NEW id (never the same id), said on the bead first.
 2. Read the lead's answer (bead notes, STATUS.md) to the two clauses of ruling (d): (i) rule 2 strict on flip
    boards, (ii) the "rule 1 not settled" sentence.
 3. Build the verdict tool BEFORE any v23 row is opened: a copy of scoreboard/tools/verdict_v22_e7.py (586 lines:
    rules -> falls -> verdict -> report, each with --check) as scoreboard/tools/verdict_v23_e7.py. What differs from
    v22's: the reference is v22 (first rows fr-keepout@v22-e7-c1, second rows of its six boards
    fr-keepout@v22-e7-rr; dev-v1 fr-keepout@v22-e7-c1/dev), NOT v21's 3-run bar; v23 has two rows on all 56 boards
    (fr-keepout@v23-e7, fr-keepout@v23-e7-rr), so there is no `falls` step (pass 2 is the re-run of every board);
    rule 2 printed twice; the SE beside rule 1; rule A against v21's bar stays beside it as a comparison.
    Test it on MADE-UP rows of this shape first (a yes by each rule, a no, a never item, a missing second row),
    then `rules` (writes and hashes the item 0 text once), then every step with --check before it prints.
    No check is written or changed after a score is printed (the lead's condition on pcb-n4o3 holds here too).
 4. Witness before rows: every board folder of the three runs has cpu.json whose cmd ends with --mask-clearance
    --grid-rules (56 + 97 + 56); the record's three runs each name router pin 26 files, 0 mismatch, evaluator e7,
    eval_commit fdd5eef, gate passed. A miss stops the verdict.
 5. The v22 mean so composed must equal the mean T2 its report published (.9650 on dev-v2 real), else stop.
 6. Report scoreboard/reports/ (json + md; line_gain {verdict, rule, vs}; per-rule readings; the re-run set = all
    56; the tree and commits; the comparison rule in force = eval.compare.decide as released with e7; rule A beside
    it, labelled a comparison; rows of every board that changed against v22 with the fallback before / last batch /
    after), evaluated.txt line, `python3 scoreboard/verify.py --check`, close the bead with the verdict in one line.
    champions.json is NOT touched; no hidden-test call.
open:
- The step went over its call cap (two attempts). Said here for the lead.
- pgrep cannot witness "no java" from a Bash call; a later spec that asks for it gets the load averages instead.
- After this task: pcb-n4o3 runs 2 and 3 (two steps a run), then pcb-vb42, pcb-c1ii.
