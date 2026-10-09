# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e3 in force (release ece601a, RELEASES line 8e8f3c6). e3 = e2
suites and metrics + rule A (dev promote = >=1 T2 win and 0 T0-T3 losses). e2 numbers are for reference only.
Champion: fr-keepout v16 (20c48ec), now with e3 rows on both suites (runs/eval/fr-keepout@v16-e3/{dev,smoke}).
Two open RFCs wait for the human (router pcbnew = pcb-7sc; evaluator track width).
Cycle 20261008-170630-c1: both beads closed in scope. Incidents unchanged (58). router/, data/, eval/ unchanged
(verified by diff). The referee hit the turn cap again (61 turns on a 40-turn budget), but it finished first.
- Builder pcb-gv2 (informational: runs/builder/reharvest/report.md, registry/runs/2026-10-08-builder-pcb-gv2-01.json):
  the 34 rejected GitHub references were rerun with pick_rules (29 upgraded rules, 5 orig; some ids repeat). 0 pass.
  8 are T3-only (T1 0, T2 1), with T3 of 5-16 on splitflap BuddyBreadboard, hackrf-one, mppt-2420-hc,
  vac-adapter, PocketBeagle and smartknob LevelShifter; 28 on smartknob BM28; 134-135 on fomu and arty.
  24 have T2 < 1, 4 have T1 > 0, and 1 has netless > .5 (Vectorscope .84). Remaining types: mostly
  copper_edge_clearance, then courtyards_overlap, footprint_type_mismatch, hole_to_hole, solder_mask_bridge.
  Many look like pad or footprint issues that no router can cause or fix.
- Referee pcb-eci: scored v16 on smoke-v1 under e3; champions.json smoke-v1 = v16 e3 (results below).
  Finding: on 10 of 13 smoke boards unconnected_legal > fr_final.unrouted, so connections are lost after
  Freerouting (import, legalize or prune). complex_hierarchy, custom_pads_test and flat_hierarchy go from 0 to 1-3 unrouted.

## Results (referee)
e3:
- fr-keepout v16 (20c48ec) smoke-v1, champion (scoreboard/reports/2026-10-08-smoke-v1-fr-keepout-v16-e3.md):
  n 14, T0 fail 0, T1 0, mean T2 .9095, clean 3/14, mean T3 0, 627 vias, max 249.8 s (video). Width scan 0/14.
  vs v13 e2 (informational, not comparable: evaluator): 3 W / 6 T / 5 L. carte_test is the only T2 win; all 5 losses are runtime.
- fr-keepout v19 (6263c98) dev-v1 (scoreboard/reports/2026-10-08-dev-v1-fr-keepout-v19-e3.md): n 97, T0 fail 0,
  T1 0, mean T2 .9986, clean 96/97 (bms-c1 has 57 unconnected), mean T3 .010, 332 vias, max 262.8 s. vs v16:
  26 W / 54 T / 17 L, 0 T0-T3 losses. T2 wins: synth-L2-1 (.929 -> 1.0) and pi-interface (.6 -> 1.0).
  Width scan 0/97. Rule A says promote; the promote is HELD for pcb-7sc. v17 had the same aggregates but used 0 mm copper.
- fr-keepout v16 dev-v1, champion: mean T2 .9937, clean 94/97, mean T3 .010, 332 vias, max 273.0 s.
- Real-reference audit (scoreboard/reports/2026-10-08-real-reference-audit.md, 8 boards): 1232 of 2424
  connections were lost at harvest. Causes: .kicad_pro not carried 553 (fixed, pcb-ivc), zone strip 132,
  KiCad 9 minimums 38, Fomu joint 77, ulx3s 0.19 mm cascade 394, real design errors 38.
e2 (reference only): Freerouting 2.4.1 dev-v1: mean T2 .9833, clean .897, mean T3 .629. On smoke-v1: T1 2,
  mean T2 .7337, clean 3/14, mean T3 62.43. null-router: T2 0. Spread (pcb-6sh): T2 deltas under .01 are noise.

## Risks
- e3 has no width check. Until e4, only compare_reports --width guards promotes.
- dev-v1 is saturated (v19 clean 96/97). dev-v2 depends on real boards, and 0 of 34 rejects pass the clean_pass
  harvest rule. T3 counts every output DRC error, including ones already in the input (metrics.py reports
  input_errors but does not subtract them). So the 8 T3-only boards can never be clean for any router.
  Fixing that is a policy decision for the human (RFC after the measurement in Next).
- Smoke has headroom (T2 .9095) but can only reject. Promotes need a dev T2 win, and only bms-c1 is left.
- e3 false positive pcb-a69 (blind/micro vias as *.Cu) can delete copper on HDI boards until e4.
- Cost: the referee hit the turn cap 8 times (pcb-eci 61/40, pcb-2rk 61/60). Champion edits are done by hand, and
  notes need a second job. pcb-j7g scripts the champion edit. The handoff turn count (~35) was wrong.
- bms-c1 uses 263-273 of 300 s and could hit the cutoff under load.
- router/ imports pcbnew (gridroute.py, 9.0.8-checked) without an ADR until pcb-7sc is decided; this also holds v19.
- One runner slot; a busy slot exits 75. Seeds are inert; noise comes from the wall-clock cutoff.

## Next (PLAN c48)
- [builder] pcb-9fk P1 (first): per T3-only reference (9 rows), input_errors on the stripped input vs reference
  T3. make_dev already excludes boards whose input has errors, so: input 0 = blocked only by the clean-reference
  rule; input > 0 = needs e4. Then the lead writes the T3 policy RFC from runs/builder/t3inherent/report.md.
- [builder] pcb-lhd P1 (after 9fk): v20 batch zone stitching (zone-zone + pad-zone vias, one refill per batch).
  Targets bms-c1 (57) and flat_hierarchy (3). Lead DRC: smoke losses after Freerouting are of two kinds. Zone
  connectivity with no deletions: flat 3, custom_pads 1, sonde 3, coldfire 9, video 8. Router legalize/starved
  deletions: stickhub 16, mixer 30, interf_u 14, carte 6. The evaluator deleted nothing (del 0, zstrip 0).
- [referee] pcb-j7g P2: set_champion.py. Score v20 only after pcb-lhd bumps the version (bead filed then).
- [human] pcb-7sc (A: ADR-0007, then promote v19 on dev and score v19 on smoke under e3), the track-width RFC
  (e4 with pcb-a69), pcb-6dm (referee MAX_TURNS 80). Later: dev-v2 manifest + release RFC.
