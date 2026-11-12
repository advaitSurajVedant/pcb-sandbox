---
name: plan-oracle-arm-fixes-more-than-target
description: E517 dfr arm fixed 13 designer bundles (35/72 nets), not just the 2 target buses; read rule must split fixed vs other nets; also builder duplicate read bead with tz-slipped defer
metadata:
  type: feedback
---
Before a ceiling/oracle job is read, check what its "designer-fixed" input actually fixes (board_summary: nets with copper, CALL.md dry-run counts). E517's dfr input fixed 809 tracks on 35 of 72 nets, while the HEADROOM rule was about 2 buses; opens on fixed nets close by construction and side-by-side mm on them is tautological.
**Why:** a ceiling rule written for the target buses would call GO from construction, not from the mechanism (same trap as E487's held-net check).
**How to apply:** pre-register in the read bead: opens split fixed v non-fixed nets, GO = total drop AND non-fixed nets not worse; mm on fixed bundles is never a GO alone; add "target cause already 0 in the new baseline -> stop" branch.
Also: the builder's launch step made its own read bead (duplicate of mine) with defer "16:00" stored as 19:12Z (tz slip). Each PLAN after a launch: bd search "E<n>" for duplicates, check defer_until in --json, defer my P0 read bead to an absolute UTC ETA so the builder doesn't claim-and-abandon it. Related: [[plan-deferred-read-check-job-done-early]].
