# placement-v4 on place-v2 under e7: run 2 (placement-v4-place-v2-e7-r2)

ONE RUN, NO VERDICT: placement-v4 (c28ee7c) on place-v2 (35 boards), run 2 of the 3 its line_gain verdict needs (evaluator e7, scorer p1, pin fr-keepout v21 f5d8428, 300 s, seed 0). No number here is compared with the grid bar: the verdict's rules are written first, in the bead's step 4.

- P0 35 of 35; T0 failures 0; boards with shorts 1; mean T2 0.917593 over all 35 boards; clean 15 of 35.
- Censored 0, router not ok 0, scorer errors 0, evaluator errors 0, boards not found 0; boards with a DRC type at kicad-cli's report cap 7.
- Longest router time 265.3 s (newer-motor-controllers_stm32f407riser; budget 300 s); longest placement 3.0 s (OpenHardwareExG_Shield_OpenHardwareExG_Shield; cap 300.0 s).
- Wall 41.6 min (2026-10-12 07:10:44 to 2026-10-12 07:52:22); 12 waves of 3 boards, the longest wave 9.
- Load: 1-minute load before the waves 1.03 to 2.89, after them 1.12 to 3.15; load-file samples [2.36, 2.54, 2.54, 1.41, 2.29]; holds 0; LOADED waves: none.
- Rule: a wave starts only at a 1-minute load under 6; LOADED = a 1-minute load above 20 in the post reading, in a runs/state/load.tsv sample inside the wave, or in a sample within 60 s after its end.
- Tree ['1d955821dab100fe5ce0418778e1670e86309760'], eval/ equal to the release commit 9bf28c5: True; suite sha256 de7d9abe.
- Closing checks: 16, failed: none. Complete run for the verdict: yes.
