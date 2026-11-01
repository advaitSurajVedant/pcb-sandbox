---
name: plan-stop-chasing-one-open-go-to-biggest-loss
description: Six core experiments (E298-E304) chased srambo's single last open on the lane board; each stopped. Next core step goes to karabas (lanes 84 vs plain 10), from the builder's overlap split.
metadata:
  type: feedback
---
Stop spending main-bet experiments on one remaining open on a board that the plain router already makes clean. E298, E299, E301, E302, E303, E304 all tried srambo's /A13 (rollback, own finisher, wire copy, pre-route wall check, sandwich test). None closed it, and E299's rollback just moved the open to /TDO.

**Why:** completion comes first in the ranking, so srambo's lane board loses to plain v40 even with 1 open, and its bundle gain (.587 vs .232) only counts on one board. karabas shows the larger, more general loss (84 opens against 10): Freerouting's wires overlap 53 of our fixed lanes there.

**How to apply:** when a core line is down to one open on one board after 2 tries, move to the board where the change loses the most and diagnose that loss with no routing first (same-net vs other-net overlap split). Related: [[plan-prelaunch-check-misses-wall-made-by-fr-end-stretch]], [[plan-fr-ignores-fixed-copper-start-at-pad]].
