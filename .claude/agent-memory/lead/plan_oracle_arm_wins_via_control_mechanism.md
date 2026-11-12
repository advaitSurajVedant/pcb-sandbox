---
name: plan-oracle-arm-wins-via-control-mechanism
description: Oracle-copper arm beat plain only through legal copper at pads (E517 P8000: plain legalize deleted 147/seed, dfr 0) → every oracle read carries per-arm deletion rows
metadata:
  type: feedback
---
E517 (P8000, 11-12): designer buses fixed + rings 5/6/6 opens v rings alone 5/2/4 v plain 19/16/16. The fixed arm's
gain over plain came from the rings/legal-copper mechanism (plain's legalize deleted 147 laid wires per seed, fixed 0),
not bus order. The "wires" cause in the autopsy was mostly laid-then-deleted copper.

**Why:** an oracle arm that inserts legal copper also removes the deletion failure; comparing it to plain credits the bus.

**How to apply:** every oracle/copper-arm read bead must carry per arm and seed legalize.deleted, fallback.cleanup.deleted,
dangling.deleted (scripts/e517_read.py); pre-register "plain deletes many, oracle ~0 = PAD-LEGALITY, not bus".
Before a bus lever on a board, check the board's wire opens are NEVER-LAID (E521-style count), and whether the board is
ring-flagged. Related: [[plan-oracle-arm-fixes-more-than-target]].
