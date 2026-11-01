---
name: plan_fr_ignores_fixed_copper_start_at_pad
description: Freerouting ignores fixed partial ribbon copper because the pad stays a valid start (E274 s2 10/10 removed as dangling) → E276 forces the start at the ribbon end (stand-in pad)
metadata:
  type: project
---
E274 s2 (2026-10-31): fixed ribbon copper aimed at the wide row still dangled; our legalize removed it only as track_dangling (s1 29/29, s2 10/10), never for a clash. Freerouting routed from the narrow pad, so b spread fell only 1571 -> 1350 (-14%), kept 1164/2844, 3 opens. Stopped by its stop line.

**Why:** any partial copper (E271 unfixed stubs ripped 35%; E274 fixed ribbons unused) loses as long as the original pad remains in the net's start set; FR picks its own path from the pad.
**How to apply:** a pre-laid partial path must remove the alternative start (E276: narrow pad dropped from the DSN net, one-pad stand-in at the ribbon end, restored on import). If E276 also fails (b > 1100 or FR does not route from the stand-in), the partial-copper line is done; the core then lays bus nets whole, pin to pin. Second form (E291 s1, 10-31): on srambo FR laid OTHER nets' wires across 189 lanes it had as fixed (496 of 570 legalize clashes: shorts 169, crossings 147). Before fixing our clean-up for fixed copper, check FR honoured it as an obstacle: raw .ses crossings + .dsn wire type (fix/protect), layer, class; a toy .dsn settles it. Third (E295 PLAN, 10-31): I wrote that check here at E291 and still planned E293 (cleaner) and E294 (join) downstream without it; one rg at PLAN showed board.dsn with 34 '(type fix)' wires for 63 lanes / 189 locked segments. Rule: when a stage loses pre-laid copper, grep the router's INPUT file for it at PLAN (1 call) before speccing any downstream fix. Related: [[plan_fixed_copper_stripped_by_own_legalize]], [[plan-prelaid-lost-fifth-time-bundle-after-route]].

- E306 (10-31, settles it): karabas 68 FR-on-lane clashes: 63 on copper ABSENT from board.dsn (18 nets, 389 mm, 12 not in lanes.json); 5 on in-dsn fix copper = 0 raw crossings. FR honours fix copper; "FR crosses lanes" was our export leaving copper out. Check at PLAN = board mm vs dsn mm PER NET, not lanes.json count (E295 "24/24 in dsn" was true and still missed 18 nets). E308 = write or strip.
- E299 s7 (10-31): "33/42 deleted FR wires overlap an in-dsn fixed lane" was read as "FR crosses fixed lanes" without the net. Split same net (FR re-lays its own net, E274) vs other net (bug in what we hand FR) before blaming FR.
