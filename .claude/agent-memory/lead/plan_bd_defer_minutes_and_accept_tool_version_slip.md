---
name: plan-bd-defer-minutes-and-accept-tool-version-slip
description: bd defer --until "+85m" means 85 MONTHS (rad7 snoozed to 2033); use +1h or ISO 2026-10-25T21:05:00Z (UTC). Owner accept tool can write the wrong eval/VERSION (e099 for e13).
metadata:
  type: feedback
---
bd defer `--until=+85m` parsed as 85 months (pcb-rad7 snoozed to 2033-11-25); "+35min" is refused; a local "2026-10-25 14:05" was read as 10:25 (past, task ready at once). Use `--until=2026-10-25T21:05:00Z` (UTC; local is -07:00) and verify with `bd show <id> --json` defer_until.

The owner's accept commit for the e13 release RFC wrote eval/VERSION = "e099" (it took the last eNNN token, runs/builder/e099/, from the RFC's last line). publish.py counts runs only when eval/VERSION names metrics.EVALUATOR, so e13 runs would not count.

**Why:** a 7-year snooze silently drops the main bet's read step; a wrong VERSION silently voids hours of Referee runs.
**How to apply:** after any snooze, print defer_until. After an "accepted (eval/VERSION = X)" commit, compare X with the RFC's title; if it differs, RFC the owner at once (lead can't write eval/VERSION), undefer the release task for its code steps, and give the Referee a fallback launch for the slot. In RFCs, avoid other eNNN tokens near the end (folder names) — see [[plan-owner-says-file-bumped-verify-before-acting]].
