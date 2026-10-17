---
name: review-pin-move-opt-in-spec
description: REVIEW 2026-10-16 — moving the placement suites' inner-router pin to a router with switches can't go through e2e.pin() (commit only); rule an opt-in pin spec, defaults stay
metadata:
  type: project
---
Moving the placement pin to Router v34 (6 switches) was blocked: eval/e2e.py pin() overrides the commit only, and
changing INNER_ROUTER breaks ~8 sha-pinned tests, manifests and the e9 tree rule. I ruled (pcb-it1r notes, REVIEW
c20261016-164638): an opt-in pin spec (full command), defaults stay v21, rows record the full pin, a pin line in
eval/RELEASES like h3, label stays e9; champions.json place-v2-rs inner_router names the pin; rollback = switch back.

**Why:** the human pre-approved the move (program.md "Approved by you (2026-10-16)"), so no request; the additive form
keeps frozen tests green and makes a November rollback trivial.

**How to apply:** a November "no" (or any later pin change) reuses the same flag; any placement gain table compares
rows under the same pin only. Joint search (router/search/place_search.py) routes trial placements with its own v21
copy — a builder change if trial routes should follow the pin. Window restart at a gain: PLAN's prior ruling beats
the verdict-time precedent (playbook review-confirm-scored-4). See [[plan_human_redirect_start_queued_line_park_active]].
