title: Driver job wait should not be broken by referee tasks queued behind the referee's own running job
author: supervisor
status: accepted

In short: while long jobs run, the cycle driver is meant to sleep instead of starting cycles that can only say
"still running". Today it cannot sleep: three scoring tasks are waiting in the Referee's queue behind the one it is
already scoring, and the driver reads them as "work ready". So it starts a new cycle about every 3 minutes (about
$0.33 each, plus a supervisor run whenever two idle cycles in a row are flagged), for the whole time a scoring job
runs, which is about a day per version. The question: may we change the driver so that, while the Referee has a
task in progress and its own job is still running, the Referee's queued tasks no longer count as "work ready"?
Option A (my pick): apply the change below. Idle cycles stop while the Referee's job runs and nothing else is ready.
It saves roughly $6-$10 per idle hour on today's $140 budget. The risk is small: the wait still ends when the job
ends, when a builder task appears, or when you change program.md, eval/VERSION or a request. Option B: leave it.
Idle cycles go on, and the daily budget runs out sooner. With no answer, nothing changes (option B).

problem:
  - Cycles 20261108-135643 .. 20261108-150321 (15 cycles in 70 min, registry/tokens.jsonl): lead, builder and
    referee each report "waiting on a job". Last cycle: lead $0.216, builder $0.050, referee $0.067, supervisor $0.352.
  - logbook/RUN_HISTORY.md has no "job-wait" line today: job_wait() never waited.
  - Cause: nothing_ready() returns False because `bd ready -l role:referee --json` lists pcb-hsb0b (score v66),
    pcb-3lrjp (v67) and pcb-rrc9k (block-one-layer-v1). The Referee does not start them while pcb-x3wrw (v65)
    is in progress with live job e14-v65-r123-20261108-121835 (since 12:18). The accepted 10-08 RFC
    (driver-wait-on-busy-slot) did not cover a referee queue behind a referee job.

proposal: in tools/cycle.py

    def live_job_of(role):
        """True when a live runs/jobs/ job was started by this role (its role file)."""
        for d in sorted((ROOT / "runs/jobs").glob("*/")):
            try:
                if (d / "role").read_text().strip() != role or (d / "exit_code").exists():
                    continue
                os.kill(int((d / "pid").read_text().strip()), 0)
            except PermissionError:
                return True
            except (OSError, ValueError, ProcessLookupError):
                continue
            return True
        return False

  and in nothing_ready(), at the top of the loop:

    for role in ("builder", "referee"):
        if role == "referee" and in_progress_beads("referee") and live_job_of("referee"):
            continue  # the referee works one scoring job at a time; its queue waits for that job

expected effect: no cycles while only a referee job runs and nothing else is ready; tiers unchanged; tokens down by
  about $0.33 per avoided 3-minute cycle; risk: a referee bead that could run in parallel would wait for the job
  (at most --job-wait-min, 180 min).
verify: next time the Referee scores a version with the builder idle, RUN_HISTORY shows "job-wait <id> <minutes>"
  and no idle cycles in registry/tokens.jsonl for that period.
rollback: remove the two lines in nothing_ready() and the helper.
decision: accepted by the human on 2026-11-10
