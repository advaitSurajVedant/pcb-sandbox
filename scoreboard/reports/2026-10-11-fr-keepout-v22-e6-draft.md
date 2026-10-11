# DRAFT: fr-keepout@v22 on dev-v2 and dev-v1 under e6, against v21's e6 bar (pcb-fq8p)

Status: draft, NO verdict. Nothing in this file is a result until the report of the verdict step exists.
The two rule texts below are copied unchanged from the description of bead pcb-fq8p (updated 2026-10-11T12:49:09Z) by scoreboard/tools/bar_pairing.py prereg, before any row of the candidate was read. They are not changed afterwards (the tool refuses to rewrite them).

## Pairing (sha256 ecdf69dcb49f)

```text
RULE, fixed here before any row is read:
- Bar: per board v21's e6 bar as published (the mean of its 3 A/A runs). Floors: dev-v2 real .005145, dev-v1 real
  .005, synthetic .005. All numbers within e6, per suite.
- line_gain: program.md's Gain rules on dev-v2's real boards (rule 1 needs +.01 mean T2 here; rules 2 and 3 as
  written, with their re-run). A new T0 or T1 failure, or a synthetic mean T2 on dev-v1 down by more than .005, is
  never a gain.
- Re-run set, fixed now: the 6 treated boards (pcbench__cat-trainer_teensy_base_pcb,
  pcbench__4_digit_hex_display_4_digit_display, pcbench__NRC2016_usb_sio, pcbench__srambo_1_srambo_1,
  pcbench__kitspace_dropbot-front-panel, pcbench__kitspace_120-channel-test-board), once each, plus, as rule 3
  says, any real board that falls by more than max(0.03, 3 x its spread), once. No other re-run.
- Two verdicts, as in v21's report: line_gain (yes or no, and by which rule) and rule A (promote or reject).
- dev-v1 guards: v22 treats none of its boards, so a difference there is run-to-run; report it against the floor.
```

## Re-run rule (sha256 3ea05a0d18e8)

```text
- Re-run set, fixed now: the 6 treated boards (pcbench__cat-trainer_teensy_base_pcb,
  pcbench__4_digit_hex_display_4_digit_display, pcbench__NRC2016_usb_sio, pcbench__srambo_1_srambo_1,
  pcbench__kitspace_dropbot-front-panel, pcbench__kitspace_120-channel-test-board), once each, plus, as rule 3
  says, any real board that falls by more than max(0.03, 3 x its spread), once. No other re-run.
```
