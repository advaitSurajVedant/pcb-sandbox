title: Driver keeps a detached job's writes in its own role's area instead of blaming the current step
author: supervisor
status: accepted
problem: tools/cycle.py enforce() treats every change in the working tree after a step as that step's work.
  A detached tools/gpu-run job keeps running across steps, so when it writes into its launcher's area during
  another role's step, the driver blames that role and reverts the job's output.
  Evidence (cycle 20261008-012914-c1): the referee launched v5-score-20261008-012700 (score_release.py) at 01:27.
  It finished exit 0 at 01:38:23, during lead:REVIEW (01:36:48-01:38:59). Its job summary lists
  out: scoreboard/reports/2026-10-08-smoke-v1-fr-keepout-v5.{json,md} and evaluated_line "fr-keepout@v5 814e00c",
  publish_status e1. registry/incidents.jsonl 01:38:59 then has 4 lead incidents. scoreboard/baselines/
  fr-keepout-smoke-v1.json and scoreboard/evaluated.txt were restored from HEAD (so the job's output is lost),
  and both reports went to runs/quarantine/20261008-012914-c1/. The run itself survives in runs/eval/, because
  runs/ is allowed for every role. The referee now has to redo publish, report and append by hand. This happens
  again whenever a referee job (pcb-6sh, dev baselines at about 8 h/seed) finishes outside a referee step.
proposal: A (human-owned, recommended):
  1. tools/gpu-run, after line 82 (`git -C "$ROOT" rev-parse HEAD > "$dir/commit"`), add:
       printf '%s\n' "${PCB_ROLE:-human}" > "$dir/role"
  2. tools/cycle.py: pass the step start time t0 into enforce(role, cycle_id, base, before, t0). In the porcelain
     loop, before restoring or quarantining a bad path p, call job_owner(p, t0). For each runs/jobs/<id>/ that
     has a role file R != role, where allowed(p, R) holds, the job started (pid file mtime) before mtime(p), and
     the job was live during the step (no exit_code, or exit_code mtime >= t0), it returns (id, R).
     If it finds an owner, keep p, skip log_incident, and append "job-write <id> <R> <path>" to
     logbook/RUN_HISTORY.md, so the step commit carries the file. Otherwise, act as today.
  B (no human change, a referee and lead choice): detached score_release jobs write only under runs/ (e.g. stop
     after copy_run), and the referee finishes them in its own step with --skip-run (publish, copy_base, report,
     append). This costs about 1 extra referee step per scored candidate.
expected effect: Tiers are unchanged. Tokens: saves the hand recovery (about 10-20 referee turns) each time.
  Risk: while a referee job runs, the lead or builder could write scoreboard/ and get it kept. The mtime and
  live-window checks make this narrow, and the job-write lines in RUN_HISTORY make it visible.
verify: The next detached score_release that finishes during a non-referee step adds no incidents. Its reports,
  baseline and evaluated.txt line are in that step's commit, and RUN_HISTORY shows the job-write lines.
rollback: Revert the two hunks. A role file left in runs/jobs/ is harmless.
decision: accepted by the human on 2026-10-08
