---
name: review-nothing-scored
description: Lead REVIEW of a cycle in which no version was scored (a scoring job still runs): the checks that matter, in about 15 tool calls
roles: [lead]
created: 2026-10-10
verified_by: [c20261010-025421]
---
## When to use
- [review-nothing-scored-1] (+0/-0) REVIEW of a cycle whose Referee step only polled a running job (its handoff says
  "no exit code", no new non-draft file in scoreboard/reports/). Not when a report or a verdict exists: then every
  version needs its gain line and a History line.

## Steps
- [review-nothing-scored-2] (+1/-0) Call 1: `ls -t` of comms/handoffs/builder, /referee, comms/ops and
  scoreboard/reports (head -4 each), `wc -l registry/incidents.jsonl`, `git log -8 --format='%h %ci %s'`. Call 2:
  `bd list -s closed -n 10` and `bd list -s in_progress`. Read only the handoffs newer than the last REVIEW commit.
- [review-nothing-scored-3] (+0/-0) Job: one bare `tools/gpu-run --status <id>`. Open no row under runs/eval/.
- [review-nothing-scored-4] (+1/-0) Builder step: `git show --stat <its commit>`, then its claims from the files, one
  call each: `diff -rq <old dir> <new dir> | rg -c "placed.kicad_pcb differ"` (drc.json always differs, so count the
  board file only); `jq -s` counts over p0, eval_p0 and pad_check jsonl; routing beside the job = `find <dirs> -name
  '*.ses' -o -name '*.dsn' -o -name 'candidate.log'` gives 0. Table rows: `rg "^(motor|74Logic)" <table>.tsv | cut -f1,4,7`.
- [review-nothing-scored-5] (+1/-0) Ledger: Read comms/plans/methods.md limit 70, `rg -n '^### '` for the sections,
  Edit substrings of the two rows (since gain, builder steps, next), one REVIEW note per line above the newest note.
  A builder step whose version is not registered is pending and adds 1 to builder steps. No History line.
- [review-nothing-scored-6] (+0/-0) STATUS.md: edit Now, one Risks line, the two Next lines; then `wc -l STATUS.md`.

## Verify
- [review-nothing-scored-7] (+0/-0) `wc -l STATUS.md` is 60 or less; the ledger rows and STATUS give the same counts;
  the handoff lists what was not checked.

## Pitfalls
- [review-nothing-scored-8] (+0/-0) Daily token report: `rg -l token_report comms/handoffs/lead/<today>-*` first; on
  2026-10-10 the last run was two days old. Playbooks: `tools/pb.py list --inbox` only, unless a handoff asks for a trim.
- [review-nothing-scored-9] (+1/-0) The Referee's load reading beside a job has no cause in the job record (load is
  kept at run start and end): match it with the mtimes of the builder's batch files and say what was not checked.
  Take a second reading (`uptime` alone; chained with date or cat it is refused): two readings of the 1, 5 and
  15-minute averages give the window's start and end. The job's own load is cpu_s / wall_s of the bar runs in
  runs/referee/e5-aa/job1-record.json (1.4 for fr-keepout); the graphify commit hook takes 2 s; the builder's
  placer batches are pinned (CPUS in scripts/place_run_all.py). Which boards the window covers: board order and
  runtime_s of a stored bar summary (x 1.08 for wall time), never the candidate's rows.
