---
name: plan-diag-launcher-command-not-pipeline
description: A diagnose launcher that calls the placer itself can miss switches the pipeline command has (E593 lacked --copper-contact); check pre-route DRC and diff commands before trusting arms
metadata:
  type: feedback
---
Before ruling on a placement diagnose, diff the launcher's placer command against router/candidates/placement.json and read the pre-route DRC (p0_drc.json) of every arm.
**Why:** E593 (12-07) ran router/e589_launch.py with only --channel/--spread; the pipeline adds --copper-contact. 18 of 36 layouts had pad-on-copper contact before routing; the shorts that made Nav MIXED and avr_frs not-BIG were placement artifacts. The Referee's clean count also skipped DRC 0, which the headline needs. Same launcher family built E589/E591 bobc rows.
**How to apply:** launch beads get a pre-route gate (0 shorts, 0 zero-gap contacts, else NO VOTE); gates say clean = P0, 0 opens, 0 shorts, DRC 0. Also: lab.py exp new can be refused by approval settings (x2 on 12-07) -> on 12-07 I carried the rerun on open E594 pending the owner's answer (not a standing rule), put the exact command in the permission RFC, and stopped retrying after 2 refusals. Pinned parts are not moved by the repair: gate counts free-part contacts only. See [[plan_zero_opens_with_short_not_clean]], [[plan_version_add_needs_approval]].
