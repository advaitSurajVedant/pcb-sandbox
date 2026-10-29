---
name: plan-builder-says-stopped-record-running
description: Builder handoff said "experiment stopped with the lesson" but lab.py still showed it running (E215 10-29) → lead runs exp stop with the numbers, frees the slot
metadata:
  type: feedback
---

When a builder handoff says an experiment was stopped (NO-GO), check `lab.py brief` / `exp show`: E215's record was still "running" with 1/3 steps on 2026-10-29 although ctf9's handoff said stopped.

**Why:** a running record holds one of the 3 slots and hides the lesson from the dashboard; the builder may lack the stop permission or forget it.

**How to apply:** at PLAN, compare each NO-GO handoff with the record; if still running, `lab.py exp stop E<n> --lesson` naming the part and numbers from the handoff, then use the slot (here a diagnose E217 for the directive the stopped exp carried, so D006 keeps an open experiment). See [[plan-learn-test-use-with-oracle-labels-first]].
