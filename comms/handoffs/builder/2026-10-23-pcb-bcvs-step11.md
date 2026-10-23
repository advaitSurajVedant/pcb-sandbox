# Handoff pcb-bcvs core step 11 (builder)
Result: bundle-core-v2 registered (candidates json, registry/pending.txt, run card 2026-10-23-builder-bcvs-step11). Task stays in progress (step 12 left). All numbers informational.
(a) Same results: HEAD core-only on 4_digit + NiMH equals step8/same_after (72 / 129 segment+via records, same hash). tests/test_bundle_core_near.py (near + bbox exits vs linear, incl. ck.kept reset) green.
(b) End to end at 600 s, runs/builder/bundle-core/step11/table.md: core made 197 of 242 on the 10 (v1 160, 81%). No shorts. Thremal-Printer clean.
Lost vs v40 (2 of 10, allowed): NRC2016 (3 opens; core 7 s of 150; handed off no_direct_path 10 + frees_room 4; lost in Freerouting hand-off, as in step 7) and 4_digit_hex (1 open; core 0 s; 30 of 30 made by core; total 524 s so Freerouting stage/timeout). A lost small board makes the Referee's line_gain NO; accepted by the plan.
Next (step 12): Referee screen of v2 on large boards for M2; investigate 4_digit (core makes everything yet 1 open: probably core copper vs final cleanup) and NRC2016.
Files: scripts/bcvs11_same.sh, bcvs11_geom.py, bcvs11_table.py, bcvs11_register.py.
