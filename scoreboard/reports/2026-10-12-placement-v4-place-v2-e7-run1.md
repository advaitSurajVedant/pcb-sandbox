# placement-v4 on place-v2 under e7: run 1 (placement-v4-place-v2-e7-r1)

ONE RUN, NO VERDICT: placement-v4 (c28ee7c) on place-v2 (35 boards), run 1 of the 3 its line_gain verdict needs (evaluator e7, scorer p1, pin fr-keepout v21 f5d8428, 300 s, seed 0). No number here is compared with the grid bar: the verdict's rules are written first, in the bead's step 4.

- P0 35 of 35; T0 failures 0; boards with shorts 1; mean T2 0.917742 over all 35 boards; clean 16 of 35.
- Censored 0, router not ok 0, scorer errors 0, evaluator errors 0, boards not found 0; boards with a DRC type at kicad-cli's report cap 7.
- Longest router time 265.7 s (newer-motor-controllers_stm32f407riser; budget 300 s); longest placement 3.0 s (OpenHardwareExG_Shield_OpenHardwareExG_Shield; cap 300.0 s).
- Wall 42.6 min (2026-10-12 05:55:09 to 2026-10-12 06:37:45); 12 waves of 3 boards, the longest wave 9.
- Load: 1-minute load before the waves 0.6 to 2.93, after them 1.15 to 3.01; load-file samples [2.87, 1.38, 2.28, 2.33, 2.33]; holds 0; LOADED waves: none.
- Rule: a wave starts only at a 1-minute load under 6; LOADED = a 1-minute load above 20 in the post reading, in a runs/state/load.tsv sample inside the wave, or in a sample within 60 s after its end.
- Tree ['a4ed70225d2a0514bc8686b8077138d0b001c5a0'], eval/ equal to the release commit 9bf28c5: True; suite sha256 de7d9abe.
- Closing checks: 16, failed: none. Complete run for the verdict: yes.
