---
name: review-screen-gain-preRule-carrying-board
description: REVIEW after a one-run screen says GAIN - undefer the confirm task, and pre-rule which gained board carries the gain (spread boards carry nothing)
metadata:
  type: feedback
---
When a Referee screen says GAIN, at REVIEW: undefer + in_progress its confirm task (claim skips deferred), and write in
the bead which gained board must stay clean in every confirm run. A board the builder showed to flip on identical
inputs (2x2 / repeat runs) is spread and carries nothing; program.md's "1 more large board" can carry it alone.
Also pre-rule in Next where the plateau count lands on YES (gain dates from the version's BUILD step, so since-gain =
steps after it) and which bar the next version faces (new champion's runs vs old bar).

**Why:** v37 (10-21 c195641): 44 vs 42, but wavegen was spread per pcb-qehh's 2x2; only Horticulture (large) counts.
A note written fast got garbled ("unclean in every... in ANY") - append one correction, defer to the Referee's tool.
**How to apply:** any screen GAIN read; see [[plan-screen-gain-confirm-without-champion-reruns]].
