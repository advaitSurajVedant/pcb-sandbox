---
name: plan-owner-blocked-referee-task-defer-lend-slot
description: Referee's in-progress task waits on the owner's version bump (e13 RFC) → bd defer it (icebox) so the idle Referee launches a builder job in its slot; undefer at the PLAN that sees eval/VERSION bumped
metadata:
  type: feedback
---
When the Referee's only in-progress task waits on the owner (release RFC, eval/VERSION not yet bumped) and the builder
slot is held by another experiment's job, `bd defer <id>` (no date) the Referee task with a note, and give the Referee a
p1 task to launch the next builder job (router/ launcher) in its own slot, blocked-by the builder task that writes it,
so it can launch the same cycle. The Referee always resumes its in-progress task first, so without the defer it idles.

**Why:** 10-25 (E098/E099): d7l7 (e13 release) waited on the owner; e099-time held the builder slot ~100 min; E098's
launch would otherwise wait 4-5 builder steps behind two job reads.

**How to apply:** first check of the next PLAN: `cat eval/VERSION`; bumped → `bd undefer` the release task, it goes
before every other Referee task. Snooze job-read tasks with `bd defer <id> --until +2h` to about the job's end so the
builder doesn't spend steps on "still running". Related: [[plan-launch-step-pairs-with-other-experiment]].
