---
name: plan-rank-classes-by-gap-vs-designer
description: A diagnose class total dominated by a board where the designer does the same thing is not the largest loss; rank classes per board after subtracting the designer's (E273, 10-31)
metadata:
  type: feedback
---
Rank a diagnose's classes by OUR minus the DESIGNER's per board, not by our raw total.

**Why:** E273 s1 named class a (copper between the bus wires) largest, 6475 of 9641 mm, but 4339 mm was Aleste where the designer spreads 8307 mm (more than our 5634), so not a loss there. On the boards where we lose (karabas, srambo, Control) a was 2135 and b (unequal pitch) 1570, close. Class a also mixed kinds (pads, same-bus wires, other-layer copper), so it couldn't pick a fix. I opened E274 on the clean class b and extended E273 once to split a.

E273 d2 (the split) confirmed it: by raw mm b (673) led, by excess over the designer a3 (another bundle's wire between, +650, karabas +452) led over b (+347), and pads between (a1) were NEGATIVE (-651: designers pass more pads). The builder reported per-board excess but not per-class excess; I had to compute it.

**How to apply:** spec the table as "class x board: ours, designer, ours minus designer", and the named winner = largest excess. in a diagnose spec, ask for each class per board next to the designer's value, and sub-kinds that map one-to-one to a fix. Before choosing "largest", check whether one board dominates. See [[plan-bundle-gap-one-board-aim-there]], [[plan-one-board-anomaly-check-all-boards-first]].
