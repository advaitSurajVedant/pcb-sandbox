---
name: plan-harness-fix-check-other-running-jobs
description: A harness fix written for one experiment (E176 with_rules) does not reach a job launched before it or a launcher that does not set its flag (E177); check every running job's log for the fix's field.
metadata:
  type: feedback
---
When a harness bug voids one experiment's job (E176: log.json board_rules {}), check every other builder job that uses the same harness for the same field, not just the experiment the fix was written for.

**Why:** E177's 3-arm job (e177-20261027-081627, started 15:16Z) used the same e143 launcher; the with_rules fix landed 15:35Z and only runs with PCB_E161=1, which e177_launch.py never set. All 3 arms had board_rules {}. I found it only by reading a finished board's log.json mid-job.

**How to apply:** after any harness fix, rg the fix's env flag in every launcher of a running or queued job, and read one finished board's log.json for the field. If a job lacks it: write the read as relative across arms only, pre-rule a per-board void test (off-arm legalize deleted, errors after pours), and only on a GO spend one rerun with the fix. Related: [[plan-harness-workdir-no-board-rules]], [[plan-registered-on-void-job-rerun-with-rules-first]].

**Also (E394, 11-05):** a default-on router change (snap_dsn in trunk_fix.apply, 22:12) landed while the Referee scored v63, whose map has no pinned commit. At PLAN, when a builder change is default-on in a module a scoring version imports, append a note to the Referee bead to list boards started after the change.
