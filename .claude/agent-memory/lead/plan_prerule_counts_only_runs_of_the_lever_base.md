---
name: plan-prerule-counts-only-runs-of-the-lever-base
description: A pre-rule "Q holds on k of N stored boards" for a lever built on version N's change must count only version N's runs; mixing older-base runs makes the bar unreachable
metadata:
  type: feedback
---
When a bead's pre-rule counts stored boards ("YES on 2 of 3 stored runs -> build"), list only runs of the base the lever stacks on, and state the minimum per that base (e.g. "1 of 1 v44 run + offline fix cleans it").
**Why:** 10-22 pcb-evgl (step 54): the trim targets v44 (v40 + guard) but R1 needed 2 of 3 boards from v44 r1 + v40 r1/r2; the v40 runs' open came from the clean-up v44's guard already stops, so Q1 could only hold on 1 → closed "no lever" while the lever was live on v44's base (router 0 opens vs scorer 1 after a 46-piece prune). Cost one window step.
**How to apply:** at PLAN, before quoting a k-of-N clause, check each listed run's version has the parent change; if the new base has 1 stored run, use an offline deterministic fix on it as the gate. Related: [[plan-router-vs-scorer-open-gap-is-a-lever]].
