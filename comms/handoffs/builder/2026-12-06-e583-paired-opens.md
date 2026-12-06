# Handoff: E583 paired opens (pcb-9jdnz, closed)
Output: runs/e583/paired.md, paired.json. Scripts: scripts/e583_run_autopsy.py (autopsy of both layouts, 3 boards), scripts/e583_paired.py (pairing, ~1 s).

Word: registered rule (raw excess >=20 pts on >=2 of 3) = CONCENTRATED: bobc 28.1, ExG 43.8, 120-ch 7.8.
Against a random-draw null (top-5 picked by count is biased up): 14.7 / 25.2 / -6.6, so only ExG clears 20 = MIXED. Lead rules.
Registered ">=60% on <=5 parts" fires on bobc only (64%).

Findings:
- bobc: U2/U3/U4 (rot 90 v 270) and DS3/DS4 (rot 180 v 0) are 180 deg from the designer; open rate 0.2-0.5 v 0-0.17.
- ExG: U1 carries 17.4 of 20 ours-only opens (its offset is 11 mm).
- 120-ch: diffuse, 25 ours-only opens on many 2-pin parts.
- Step 0: 227 v 193 are all-board totals. On the 3 boards: placediff 93, causes.md 86, E581 alone 89 (used).

Method caveat: pairing is per net (ours-only = ours opens minus designer opens on the net), since pad positions differ between layouts. Part share of connections = ratsnest endpoints of our unrouted placement.

Left: E583 is over budget (step 2 of 1); the lead decides the next test (hybrid layout on bobc and ExG parts, or stop). Nothing routed, no placer change.
