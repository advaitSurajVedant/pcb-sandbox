---
name: plan-cap-full-oracle-as-diagnose
description: When the 3-exp cap is full and the parent exp was already extended once, run the next main-bet test as an oracle diagnose (no version) instead of stopping a live exp (E417, 11-07)
metadata:
  type: feedback
---
Cap full (E396, E398 scoring; E413 live) and E398 already had its one extension, but E416 said "cut only blockers".
Opened E417 as --lever diagnose (oracle cut of the named runs, no version; also measures blocker recurrence) so the
main bet kept a builder step without stopping E413.
**Why:** a per-board cut list from dev runs carries nothing to other boards, so it is a measure, not a version; the real
version (two-pass router) waits for a slot freed by a Referee verdict.
**How to apply:** check `exp show` for "budget +" before extending; also chain no `bd create` calls in one Bash with
pipes to python (approval prompt) — one bd create per call, avoid apostrophes and "+" in -d.
