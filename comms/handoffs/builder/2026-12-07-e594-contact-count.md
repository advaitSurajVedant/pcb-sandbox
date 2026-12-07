# Handoff: pcb-bmzeq contact repair check (write-only, nothing routed)
- Step 0: job e595-split running (heartbeat ok), runs/e595/rows.jsonl not yet written (first layout still routing; only out/clock_cb2 exists). `e595_release.py --verify` -> mismatch []. ETA not computable (0 rows); strategy worst case 5.1 h from 05:24.
- 1 Fill command: router/e589_launch.py:28-31 (used by e594_launch via build_layout) already appends --copper-contact. Before: `placer in fixed out --budget-s 120 --channel 1 --spread 2`; after: same + `--copper-contact` (= placement.json, budget value aside). No code change needed this step.
- 2 avr_frs candidates 6-15 rebuilt with the flag: all P0 ok; pre-route DRC shorts 0, clearance 0, zero-gap 0 on all 10 (runs/e594/avr_preroute.json; old run kept as avr_p0_nocc.json).
- 3 Record run (v10 pin74 r1-r3, 14 boards unclean in all 3): only 2 have pre-route contacts: NavigationThing 3 (LED11/LED12 pads v F.Cu text "Robotika Brno", clearance) and clock_cb2 2 shorts (U3 PTH pad 15 v C4's own netless footprint segment); kind = pad v text/graphics. No board has 0 opens and 0 shorts, so no contact alone keeps one unclean (best T2 .9912 cb2). runs/e595/record_preroute.md.
- 4 Designer's own placed cb2 and VGA: 0 contacts each (runs/e595/designer_preroute.json). So C3-v-edge and VGA U2/C4/R21/D3-v-P2 contacts are repair gaps of our placer, not a rule stricter than the designer's.
- Gate sanity: `scripts/e594_preroute.py one runs/e595/cb2/arms/clock_cb2/PIN-DES-state0` reports the known C3 v edge contact.
- Not done: repair gap (pad v netless pad of fixed part, copper v edge) left to the lead's decision; placer untouched.
- New file: scripts/e594_preroute.py (modes avr|designer|record|one).
