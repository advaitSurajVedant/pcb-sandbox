---
name: kicad-cli-drc-quirks
description: Verified kicad-cli 9.0.8 DRC behaviours (report caps, net re-propagation, stored fills, exclusions, ignored severities, warnings-only floating copper) and demo caveats that shape metrics, canaries and suites
metadata:
  type: project
---
Verified 2026-10-07 on kicad-cli 9.0.8 (details in eval/README.md "Known behaviour"):
- Report caps (re-verified 10-15, pcb-mrxc R10 probe): 199 per type, 499 for clearance AND unconnected; SOFT
  (threads overshoot: clearance 530 of 1500 real, a 199 type at 200) and the reported subset at the cap changes from
  run to run (74Logic: 518/517/516, 443 common) -> anything read from a capped list is not reproducible.
- Older note: at most 199 violations per type, 499 unconnected items. Raw counts under-report on big boards
  (video: 499 reported, 1458 real). metrics.unconnected() partitions nets; legal pruning iterates.
  Router-side gates on raw counts are blind above the cap (v9 reroute on video: [0,499,0] both sides; pcb-3mq).
  When a candidate_info score sits at 499 or 199, read it as capped.
- KiCad re-nets a mislabelled track/via to its cluster's pad net (no short unless two pad nets join), so a
  wrong label looks clean in DRC. metrics own check eval_net_mismatch covers pad ends + shared end points.
- Floating copper and copper fully outside the board give only track_dangling/via_dangling warnings (netted
  floating tracks also add 1 unconnected item; floating vias do not). metrics.POLICY forces dangling to error;
  eval_copper_outside_board covers off-board copper. 0 of 11 zero-error demos has dangling items.
- Crossing tracks of two nets report `tracks_crossing`, not `shorting_items`: T1 counts both.
- A net touching netless copper (copper text, graphic, pad without net) is `shorting_items` if KiCad visits
  the netless item first, else `clearance` with "actual 0.0000 mm": order/thread dependent, so identical
  copper got T1 0 vs 1 (flat_hierarchy). T1 = metrics.count_shorts (net-net contacts + netless bridges),
  never the raw type count. Raw DRC types are not stable labels; classify from item nets (uuid lookup).
- DRC uses the zone fills stored in the file and never refills, so fills count as copper for connectivity.
- Project `drc_exclusions` had no effect in 12 key-format attempts; integrity rejects any change to them.
- `rule_severities: ignore` removes a type from the JSON completely: always rules_from=input + POLICY.
- `lib_footprint_issues/mismatch` depend on the machine's fp-lib-table: metrics.ENV_TYPES, never counted.
- Demo caveats: RoyalBlue54L-Feather.kicad_pcb is malformed (eval.sexpr rejects it); multichannel_mixer
  unrouted/routed differ beyond routing (pcb-vwi); microwave, custom_pads_test, NFC antenna, interf_u and
  multichannel_mixer have DRC errors as shipped, so they are not clean controls.

**Why:** each of these is a way a metric could silently count a hacked or broken board as clean.
**How to apply:** check this list before changing metrics, canaries, suite manifests or the KiCad version.
