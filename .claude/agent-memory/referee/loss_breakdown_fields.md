---
name: loss-breakdown-fields
description: What stored e5 rows can and cannot say about where connections are lost; the time-cap proxy and the fields that are missing
metadata:
  type: project
---

Stored rows can split a board's lost connections only by subtraction: A = min(lost, fr_final.unrouted),
B = max(0, lost - fr_final.unrouted). They hold no net or pad, so they never show which connection or why.
Tool: scoreboard/tools/loss_breakdown.py (pcb-nig, 2026-10-10; diagnosis, not a result). Its RUNS list is typed in:
for a new champion, change the four paths and the lead's check sums.

**Why:** the lead orders joint-search moves from this; a wrong field reading would send work to the wrong stage.

**How to apply:**
- fr-keepout rows do not store the first pass's duration. Proxy: reroute.remaining_s <= budget_s - 20 - job_timeout_s
  (77.0 at 300 s; 20 = REROUTE_MARGIN_S, check it at the candidate's router commit with git show). It is an upper
  bound (export, import and legalize are in it). On v16 the gap was clear: largest yes 72.5, smallest no 102.0.
  Plain Freerouting rows store freerouting_s: compare it with job_timeout_s directly.
- freerouting_exit "ok" in all rows means the hard limit never acted; the limit that acts is the job timeout.
- fr_final is missing on some rows (mppt-2420-hc in every v16 run; 3 boards for plain): keep them unsplit.
- An evaluator error row carries the error at tiers.detail.error with unconnected_legal null, while the raw
  T0_integrity_ok stays true: find it by the "error" flag, not by T0. See [[prune-cap-error-row]].
- One board can hold most of the total (Aleste: 56% of v16's lost): give the shares with and without it.
- stitch.after is the router's own last unconnected count; on v16 it differed from the Referee's lost on 3 rows
  per run, by at most 2.
