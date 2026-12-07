---
name: plan-free-arm-beats-record-compare
description: When a diag launcher's unpinned control arm comes out clean on boards the record e2e run never cleans (E595 cb2 3/3, Nav 2/3), run a write-only record-vs-launcher diff before any placement bet, beside the main-bet launch
metadata:
  type: feedback
---
A control arm (our own placer, nothing pinned) in a diag launcher came out clean where the record run is 0/3 (E595, 12-07: clock_cb2 3/3, NavigationThing 2/3; record had pad-on-text contacts, 1 short / 6-7 DRC each run).
**Why:** the record may predate a repair (--copper-contact) or use other placer settings/router; that is a cheap end-to-end gain hiding as "noise", and claiming it from single launcher runs would mislead the owner.
**How to apply:** both pre-set branches can fire at once: launch the main-bet job (BIG board) and give the diff (placer argv, flag at record commit, router/time, contacts) as a P2 write-only bead to run while the job routes. Don't count it as a step of the main bet. Tell the owner "surprise, checking why", not "two more clean boards". Related: [[plan-diag-launcher-command-not-pipeline]].
