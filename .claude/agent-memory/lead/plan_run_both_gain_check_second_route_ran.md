---
name: plan-run-both-gain-check-second-route-ran
description: A "plan works" gain read from a run-both harness whose second route never ran (E176 rerun: v40 score failed, hybrid returned early) was reported to the owner; check per-route log lines first
metadata:
  type: feedback
---
Before reporting a gain from a "run A, then B, keep the better" harness, check each board's log shows route B actually ran (planner lines, B's saved board with a run-time mtime). E176's rerun: rules-in/ lacked input.designer.json, so the harness's score of v40 failed and hybrid() returned before the plan; 120-ch 30 / PSLab 25 open were plain v40 at the longer e14 time (e13: 61/63). I told the owner "the bus plan works" and had to correct STATUS and 5 directive plans (c20261027-111101).

**Why:** a gain from a changed time budget looks like the new route's gain when both change in one run; false good news to the owner costs trust and wastes cycles.

**How to apply:** any read with two changes at once (new route + new time/rules) → spec a per-route evidence line (route ran: yes/no, its board path, its log stage lines) and compare the new route against the old one at EQUAL time (E181 step 3 plan-only at e14 vs v40 at e14). Same at registration (c155550, E182 v53): a new run-both scorer entry smoke-tested only at 150 s on one board → pre-rule in the Referee's score task an early check of the first 5-10 finished boards (both arm keys, budgets and FR cap > 0; stop + builder fix on fail), so a fault costs minutes, not the overnight job. Related: [[plan-stale-pick-record-check-mtime-before-lesson]], [[plan-harness-workdir-no-board-rules]].
