---
name: plan-transfer-board-split-first
description: Before moving a placement win (E591 bobc) to a 2nd board, run the big/small split diag there first (E592 120-channel); e2e autopsy summary empty ≠ clean
metadata:
  type: feedback
---
A placement generator that won on one board (E591 bobc, C009 x3 8/17/10) is not moved to another board until a split diag (E589-style: designer big parts pinned v ours, same job, 3 fills) shows that board's gap sits in the big parts, its designer big poses pass P0, and it has enough >8-pin parts (E592 on 120-channel, 30 v designer 11, via 21).
**Why:** bobc had all three facts before E591; ExG lacked P0-legal designer poses (E589 unreadable). Advisor caught a straight generator bet 12-07.
**Update 12-07 (E592 void, strategy 01:45):** 120-channel has 0 big parts (258 two-pad parts): count big parts as step 1 of any split bead, with a per-board NO VOTE rule. Designer-placement opens are in runs/e580/out/table.md (120ch = 14, not 11; bobc 9, ExG 11: none clean, so a big-board placement win adds no clean board). Clean-count targets are the small boards: clock_cb2 and iCE40 (designer layout P0-legal, 0 opens), NavigationThing, VGA, avr_frs (0 opens, P0-illegal) → E593 split by clean counts of 3, E594 any-board generator.
**How to apply:** runs/e580/causes.md = OUR e2e opens by cause per board (designer-placement opens are elsewhere in runs/e580/out; "designer 11" for 120ch came from older memory, not re-read); runs/e575/boards.json is old v5-e12. `autopsy.py summary joint-search-v10-...` prints 0 opens on 0 boards for e2e runs: empty, not clean; use same-job control as the bar. Related [[plan-local-or-global-split-before-generator]].
