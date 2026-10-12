# placement-v4 on place-v2 under e7: run 3 (placement-v4-place-v2-e7-r3)

ONE RUN, NO VERDICT: placement-v4 (c28ee7c) on place-v2 (35 boards), run 3 of the 3 its line_gain verdict needs (evaluator e7, scorer p1, pin fr-keepout v21 f5d8428, 300 s, seed 0). No number here is compared with the grid bar: the verdict's rules are written first, in the bead's step 4.

- P0 35 of 35; T0 failures 0; boards with shorts 1; mean T2 0.918641 over all 35 boards; clean 14 of 35.
- Censored 0, router not ok 0, scorer errors 0, evaluator errors 0, boards not found 0; boards with a DRC type at kicad-cli's report cap 7.
- Longest router time 265.7 s (newer-motor-controllers_stm32f407riser; budget 300 s); longest placement 3.1 s (OpenHardwareExG_Shield_OpenHardwareExG_Shield; cap 300.0 s).
- Wall 42.0 min (2026-10-12 10:13:26 to 2026-10-12 10:55:25); 12 waves of 3 boards, the longest wave 9.
- Load: 1-minute load before the waves 0.25 to 3.2, after them 1.24 to 4.02; load-file samples [2.05, 2.05, 1.27, 2.43, 2.43, 3.17, 3.17]; holds 0; LOADED waves: none.
- Rule: a wave starts only at a 1-minute load under 6; LOADED = a 1-minute load above 20 in the post reading, in a runs/state/load.tsv sample inside the wave, or in a sample within 60 s after its end.
- Tree ['0cfccf2a6e6cf498adfb52e590dd2d523edb03c5'], eval/ equal to the release commit 9bf28c5: False; suite sha256 de7d9abe.
- eval/ counts by the tree rule (it differs from the release commit only in eval/RELEASES and release h2's three files): True. Placed boards equal to placement-v4-place-v2-e7-r1's by sha256: 35 of 35. Referee's ruling of pcb-jy5i step 3 (bd note 2026-10-12 10:13, before wave 1): a run from a main tree whose router/ differs from run 1's tree (placement-v6's default-off switch, 38c2535) counts when the placer's archive tree equals c28ee7c blob for blob (the recorder's check) and the sha256 of every placed board equals the reference run's; no module under eval/ imports router/, the placer and the inner router run from git archives.
- Closing checks: 17, failed: none. Complete run for the verdict: yes.
